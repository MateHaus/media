"""Renders MateHaus listing carousels (the approved Capalaba format) for jobs from the MateHaus backend.
Each job: {"n": listing number, "L": {...}} with photo web addresses in L.photos. Output: m/r<n>-01.jpg ... (served at https://media.matehaus.com.au/m/)."""
import json, os, sys, urllib.request, tempfile, cv2, numpy as np
sys.path.insert(0, os.path.dirname(__file__))
from make_post3 import cover, slide
from story import story

def get(u):
    req = urllib.request.Request(u, headers={'User-Agent': 'MateHaus-media'})
    data = urllib.request.urlopen(req, timeout=60).read()
    img = cv2.imdecode(np.frombuffer(data, np.uint8), cv2.IMREAD_COLOR)
    if img is None: raise ValueError('not a picture')
    return img

jobs = json.load(open(sys.argv[1])).get('render', []) if os.path.exists(sys.argv[1]) else []
os.makedirs('m', exist_ok=True)
for j in jobs:
    n = str(j.get('n', '')); L = j.get('L') or {}
    if not n.isdigit() or not L.get('photos'): continue
    if os.path.exists('m/r%s-01.jpg' % n): continue
    try:
        imgs = [get(u) for u in L['photos'][:10]]
        tmp = tempfile.mkdtemp(); k = len(imgs)
        cover(imgs[0], L, '%s/01.jpg' % tmp)
        for i in range(1, k): slide(imgs[i], L, '%s/%02d.jpg' % (tmp, i + 1), i + 1, k)
        story('%s/01.jpg' % tmp, n, '%s/story.jpg' % tmp)
        os.replace('%s/story.jpg' % tmp, 'm/r%s-story.jpg' % n)
        for i in range(k): os.replace('%s/%02d.jpg' % (tmp, i + 1), 'm/r%s-%02d.jpg' % (n, i + 1))
        print('rendered', n, k)
    except Exception as e:
        print('failed', n, e)
