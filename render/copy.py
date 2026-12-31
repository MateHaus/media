"""Copies the Wix pictures TikTok posts wait for into m/ (served at https://media.matehaus.com.au/m/)."""
import json, os, re, sys, urllib.request
try: names = json.load(open(sys.argv[1])).get('files', [])
except Exception: names = []
os.makedirs('m', exist_ok=True)
for n in names:
    if not re.fullmatch(r'[0-9a-f]{6}_[0-9a-f]{32}~mv2\.(jpg|jpeg|webp)', n): continue
    out = 'm/' + n.replace('~', '-')
    if os.path.exists(out): continue
    try: urllib.request.urlretrieve('https://static.wixstatic.com/media/' + n, out); print('copied', out)
    except Exception as e: print('skip', n, e)
