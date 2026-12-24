"""Texture import settings of all models: video-card compression, size limits by kind.
python3 tools/import_settings.py   (after the first --import of new models, then --import again)
"""
import glob, os, re

os.chdir(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
n = 0
for f in glob.glob('assets/models/**/*.jpg.import', recursive=True) + glob.glob('assets/models/**/*.png.import', recursive=True):
    kind = f.split('/')[2]
    nor, orm = 'normal' in f, 'orm' in f
    lim = {'tanks': 1024 if nor or orm else 0, 'buildings': 1024 if nor or orm else 0, 'soldiers': 512 if (nor or orm) and '_inf_' in f else 0}.get(kind)
    s = open(f).read()
    if lim is None:
        continue
    t = re.sub(r'compress/mode=\d', 'compress/mode=2', s)
    t = re.sub(r'compress/normal_map=\d', f'compress/normal_map={int(nor)}', t)
    t = re.sub(r'detect_3d/compress_to=\d', 'detect_3d/compress_to=0', t)
    t = re.sub(r'process/size_limit=\d+', f'process/size_limit={lim}', t)
    if t != s:
        open(f, 'w').write(t)
        n += 1
print('import settings changed:', n)
