# Builds dishes.json (meals and dishes as eaten, e.g. restaurant pizza, burgers, curries) from the
# USDA FoodData Central "Survey (FNDDS)" foods, which are public domain. Download and unzip
#   https://fdc.nal.usda.gov/fdc-datasets/FoodData_Central_survey_food_json_2024-10-31.zip
# then run:
#   py -3 tools/mkdishes.py <folder>/surveyDownload.json dishes.json
# Rows are [name, kcal, carbs, fat, protein, "portion|grams;...", 1] per 100 g (the 1 marks a dish).
import json, sys, re
src, out = sys.argv[1], sys.argv[2]
F = json.load(open(src, encoding='utf-8'))['SurveyFoods']
# leave out categories that are plain ingredients (already in foods.json) or not food for adults
SKIP = re.compile(r'^(Baby |Formula|Human milk|Baby water|Bottled water|Tap water|Enhanced water|Flavored or carbonated water|'
                  r'Not included|Sugar substitutes|Butter and animal fats|Margarine|Sugars and honey|Milk, (whole|lowfat|nonfat|reduced fat)$)')
NUM = {'208': 'k', '205': 'c', '204': 'f', '203': 'p'}
def pclean(d):
    d = re.sub(r'\s+', ' ', d or '').strip()
    if d.lower() == 'quantity not specified': return '1 usual serving'
    d = d.replace('"', ' in').replace('  ', ' ')
    if not re.match(r'^[\d./]', d): d = '1 ' + d
    return d
rows = []
for f in F:
    cat = (f.get('wweiaFoodCategory') or {}).get('wweiaFoodCategoryDescription') or ''
    if SKIP.match(cat): continue
    n = {}
    for x in f.get('foodNutrients', []):
        k = NUM.get((x.get('nutrient') or {}).get('number'))
        if k and 'amount' in x: n[k] = float(x['amount'])
    if not all(k in n for k in 'kcfp'): continue
    ps, seen = [], set()
    pl = sorted(f.get('foodPortions', []), key=lambda p: (0 if (p.get('portionDescription') or '').lower() == 'quantity not specified' else 1, p.get('sequenceNumber') or 99))
    for p in pl:
        g = p.get('gramWeight') or 0
        d = pclean(p.get('portionDescription'))
        if g <= 0 or not d or len(d) > 40 or d in seen: continue
        seen.add(d); ps.append(d + '|' + ('%g' % round(g, 1)))
    name = re.sub(r'\s+', ' ', f['description']).strip()
    name = re.sub(r', NFS\b', '', name).replace('NS as to ', 'any ')
    if name.lower().startswith('pizza'):
        ps = [x.replace('1 piece', '1 slice') for x in ps]
    ps = [x.replace(', NFS', '') for x in ps if 'surface inch' not in x and 'bagel' not in x and 'English muffin' not in x]
    rows.append([name, round(n['k']), round(n['c'], 1), round(n['f'], 1), round(n['p'], 1), ';'.join(ps[:5]), 1])
rows.sort(key=lambda r: r[0].lower())
s = json.dumps(rows, separators=(',', ':'), ensure_ascii=False)
open(out, 'w', encoding='utf-8').write(s)
print(len(rows), 'dishes', len(s) // 1024, 'KB')
