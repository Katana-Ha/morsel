# Builds foods.json (used by "Look up" in the New food dialog) from USDA FoodData Central,
# which is public domain. Download and unzip the Foundation Foods JSON and SR Legacy CSV
# from https://fdc.nal.usda.gov/download-datasets into <folder>/ff and <folder>/sr, then run:
#   py -3 tools/mkfoods.py <folder> foods.json
import csv, json, sys, re, os
base, out = sys.argv[1], sys.argv[2]
sr = os.path.join(base, 'sr', 'FoodData_Central_sr_legacy_food_csv_2018-04')
KEEP = {1,2,4,5,6,9,10,11,12,13,14,15,16,17,18,19,20}
rd = lambda f: csv.DictReader(open(os.path.join(sr, f), encoding='utf-8'))
units = {r['id']: r['name'] for r in rd('measure_unit.csv')}
foods = {r['fdc_id']: r['description'] for r in rd('food.csv') if int(r['food_category_id'] or 0) in KEEP}
NID = {'1008': 'k', '1005': 'c', '1004': 'f', '1003': 'p'}
nut = {}
for r in rd('food_nutrient.csv'):
    if r['fdc_id'] in foods and r['nutrient_id'] in NID:
        nut.setdefault(r['fdc_id'], {})[NID[r['nutrient_id']]] = float(r['amount'])
def clean(s):
    s = re.sub(r'\s*\([^)]*\)', '', s or '').strip(' ,')
    return re.sub(r'\s+', ' ', s)
def pdesc(amount, unit, mod, desc):
    amt = ('%g' % float(amount)) if amount else '1'
    u = '' if unit in ('undetermined', '', None) else unit
    t = clean(' '.join(x for x in [u, mod or desc] if x))
    return (amt + ' ' + t).strip() if t else ''
por = {}
for r in rd('food_portion.csv'):
    if r['fdc_id'] not in foods: continue
    d = pdesc(r['amount'], units.get(r['measure_unit_id'], ''), r['modifier'], r['portion_description'])
    g = float(r['gram_weight'] or 0)
    if d and g > 0 and len(d) <= 40: por.setdefault(r['fdc_id'], []).append((d, round(g, 1)))
rows = {}
def add(name, n, ps):
    if not all(k in n for k in 'kcfp'): return
    name = re.sub(r"\s*\(Includes foods for USDA's Food Distribution Program\)", '', name)
    vol = re.compile(r'\b(cup|tbsp|tablespoon|tsp|teaspoon|oz|fl oz|NLEA|package|serving|lb|pint|quart|slice)s?\b', re.I)
    ps = sorted(ps, key=lambda x: (1 if vol.search(x[0]) else 0))
    seen, pl = set(), []
    for d, g in ps:
        if d in seen: continue
        seen.add(d); pl.append(d + '|' + ('%g' % g))
    rows[name] = [name, round(n['k']), round(n['c'], 1), round(n['f'], 1), round(n['p'], 1)] + ([';'.join(pl[:3])] if pl else [])
for fid, name in foods.items():
    add(name, nut.get(fid, {}), por.get(fid, []))
# Foundation foods (newer analyses) win on the same name
ff = json.load(open(os.path.join(base, 'ff', 'foundationDownload.json'), encoding='utf-8'))['FoundationFoods']
FN = {'208': 'k', '957': 'k2', '958': 'k3', '205': 'c', '204': 'f', '203': 'p'}
for f in ff:
    n = {}
    for x in f.get('foodNutrients', []):
        num = (x.get('nutrient') or {}).get('number')
        if num in FN and 'amount' in x: n[FN[num]] = float(x['amount'])
    n.setdefault('k', n.get('k3', n.get('k2')))
    if n.get('k') is None: continue
    if 'c' not in n: n['c'] = 0.0
    ps = []
    for p in f.get('foodPortions', []):
        d = pdesc(p.get('amount') or 1, (p.get('measureUnit') or {}).get('name', ''), p.get('modifier', ''), p.get('portionDescription', ''))
        if d and p.get('gramWeight') and len(d) <= 40: ps.append((d, round(p['gramWeight'], 1)))
    add(f['description'], n, ps)
data = sorted(rows.values(), key=lambda r: r[0].lower())
s = json.dumps(data, separators=(',', ':'), ensure_ascii=False)
open(out, 'w', encoding='utf-8').write(s)
print(len(data), 'foods', len(s)//1024, 'KB')
