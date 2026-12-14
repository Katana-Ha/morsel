# Builds nzfoods.json from the New Zealand Food Composition Database (FOODfiles 2024),
# (c) The New Zealand Institute for Bioeconomy Science Limited and the Ministry of Health (New Zealand).
# Use is subject to the terms of use at https://www.foodcomposition.co.nz/terms : values are kept exactly
# as published (not rounded or changed), and the app credits the source and links the terms.
#
# Download https://www.foodcomposition.co.nz/downloads/foodfiles-2024-v1.msi and unpack it without
# installing (tools/msiunpack.py, then `expand.exe main.cab -F:* <folder>`), then run:
#   py -3 tools/mknzfoods.py <folder> nzfoods.json
# Rows are [name, kcal, carbs, fat, protein, "portion|grams;...", 2, "other names"] per 100 g (2 marks NZ).
import json, sys, os, re
base, out = sys.argv[1], sys.argv[2]
def rows(f):
    def dec(b):
        try: return b.decode('utf-8')
        except UnicodeDecodeError: return b.decode('cp1252', errors='replace')
    L = [dec(b).rstrip('\r') for b in open(os.path.join(base, f), 'rb').read().split(b'\n')]
    hdr = L[1].split('~')
    for l in L[2:]:
        if l.strip(): yield dict(zip(hdr, l.split('~')))
def num(s):
    s = (s or '').strip()
    try: return float(s) if '.' in s else int(s)
    except ValueError: return None
# energy as on NZ labels (FSANZ, available carbohydrate), falling back to total metabolisable energy
WANT = {'ENERC_FSANZ2_KCAL': 'k', 'ENERC_KCAL': 'k2', 'CHOAVL_FSANZ': 'c', 'CHOAVL': 'c2', 'FAT': 'f', 'PROT': 'p'}
val = {}
for r in rows('StandardDataFT'):
    k = WANT.get(r['Component Identifier'])
    if k and r.get('Matrix Unit Code') == 'W':
        v = num(r['Value'])
        if v is not None: val.setdefault(r['FoodID'], {})[k] = v
por = {}
for r in rows('Csm'):
    g = num(r.get('Measure'))
    d = re.sub(r'\s+', ' ', r.get('CSM') or '').strip()
    if d and g and g > 0 and len(d) <= 50: por.setdefault(r['FoodID'], []).append(d + '|' + str(g))
data = []
for r in rows('Names'):
    n = val.get(r['FoodID'], {})
    k = n.get('k', n.get('k2')); c = n.get('c', n.get('c2'))
    if k is None or c is None or 'f' not in n or 'p' not in n: continue
    name = re.sub(r'\s+', ' ', r.get('Short Food Name') or r['Food Name']).strip()
    alt = re.sub(r'\s+', ' ', ' '.join([r['Food Name'], r.get('AlternativeNames') or ''])).strip()
    data.append([name, k, c, n['f'], n['p'], ';'.join(por.get(r['FoodID'], [])[:6]), 2, alt])
data.sort(key=lambda r: r[0].lower())
s = json.dumps(data, separators=(',', ':'), ensure_ascii=False)
open(out, 'w', encoding='utf-8').write(s)
print(len(data), 'NZ foods', len(s) // 1024, 'KB')
