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
import subprocess, glob
def video(n):
    # 2 Jan 2027: YouTube Short = the story cover, then every slide, 3 s each, on a navy 1080x1920 frame
    fr = ['m/r%s-story.jpg' % n] + sorted(glob.glob('m/r%s-[0-9][0-9].jpg' % n))
    t = tempfile.mkdtemp(); lst = os.path.join(t, 'l.txt')
    with open(lst, 'w') as f:
        for x in fr: f.write("file '%s'\nduration 3\n" % os.path.abspath(x))
        f.write("file '%s'\n" % os.path.abspath(fr[-1]))
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'concat', '-safe', '0', '-i', lst, '-f', 'lavfi', '-i', 'anullsrc=r=44100:cl=stereo',
        '-vf', 'scale=1080:1920:force_original_aspect_ratio=decrease,pad=1080:1920:(ow-iw)/2:(oh-ih)/2:color=0x121F30,fps=30,format=yuv420p',
        '-shortest', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '28', '-c:a', 'aac', '-b:a', '64k', '-movflags', '+faststart', 'm/r%s.mp4' % n], check=True)
    print('video', n)

for j in jobs:
    n = str(j.get('n', '')); L = j.get('L') or {}
    if not n.isdigit() or not L.get('photos'): continue
    if os.path.exists('m/r%s-01.jpg' % n):
        if L.get('video') and not os.path.exists('m/r%s.mp4' % n) and os.path.exists('m/r%s-story.jpg' % n):
            try: video(n)
            except Exception as e: print('video failed', n, e)
        continue
    try:
        imgs = [get(u) for u in L['photos'][:10]]
        tmp = tempfile.mkdtemp(); k = len(imgs)
        cover(imgs[0], L, '%s/01.jpg' % tmp)
        for i in range(1, k): slide(imgs[i], L, '%s/%02d.jpg' % (tmp, i + 1), i + 1, k)
        story('%s/01.jpg' % tmp, n, '%s/story.jpg' % tmp)
        os.replace('%s/story.jpg' % tmp, 'm/r%s-story.jpg' % n)
        for i in range(k): os.replace('%s/%02d.jpg' % (tmp, i + 1), 'm/r%s-%02d.jpg' % (n, i + 1))
        print('rendered', n, k)
        if L.get('video'):
            try: video(n)
            except Exception as e: print('video failed', n, e)
    except Exception as e:
        print('failed', n, e)
