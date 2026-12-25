"""Marks objects of data/art/assets.json as 'в игре' when their model file exists. Never touches 'approved'.
python3 tools/assets_status.py
"""
import json, os, re

os.chdir(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
P = 'data/art/assets.json'
a = json.load(open(P))
for o in a['objects']:
    m = re.match(r'(ussr|usa|ger)_(tank|inf|bld)_\d+$', o['id'])
    if not m:
        t = {'tree_02': 'pine', 'tree_03': 'spruce', 'tree_04': 'oak', 'tree_06': 'poplar', 'tree_07': 'willow', 'tree_08': 'apple', 'tree_09': 'palm'}.get(o['id'])
        fs = [f'assets/models/env/{t}_{k}.glb' for k in (1, 2)] if t else [f'data/maps/{o["id"]}.json'] if o['id'].startswith('map_') else []
        if fs and all(map(os.path.exists, fs)):
            o['status'], o['files'] = 'в игре', fs + [x for x in o['files'] if x not in fs]
        continue
    d = {'tank': 'tanks', 'inf': 'soldiers', 'bld': 'buildings'}[m[2]]
    f = f'assets/models/{d}/{o["id"]}.glb'
    if os.path.exists(f):
        o['status'] = 'в игре'
        o['files'] = [f] + [x for x in o['files'] if x != f]
j = lambda x: json.dumps(x, ensure_ascii=False)
with open(P, 'w') as f:
    f.write('{\n"statuses": %s,\n"note": %s,\n"objects": [\n%s\n]\n}\n' % (j(a['statuses']), j(a['note']), ',\n'.join(j(o) for o in a['objects'])))
print({s: sum(o['status'] == s for o in a['objects']) for s in a['statuses']}, 'of', len(a['objects']))
