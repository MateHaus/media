"""MateHaus listing carousel v2 — two premium styles (A, B). 1080x1350 for Facebook + Instagram.
Everything important sits above the bottom 190 px (Instagram puts its caption/controls there)."""
import sys, json, math, cv2, numpy as np, cairocffi as cairo
from make_post import (W, H, NAVY, TURQ, BEIGE, YEL, WHITE, font, tw, text, rrect, logo, site, icon_bed, icon_bath, icon_car)

SAFE = 190          # bottom band kept free of important content
DEEP = (0x1E/255, 0x7F/255, 0x76/255)

def enhance(img):
    """crisper, cleaner photo: gentle local contrast + unsharp mask"""
    lab = cv2.cvtColor(img, cv2.COLOR_BGR2LAB); l, a, b = cv2.split(lab)
    l = cv2.createCLAHE(clipLimit=1.6, tileGridSize=(8, 8)).apply(l)
    img = cv2.cvtColor(cv2.merge((l, a, b)), cv2.COLOR_LAB2BGR)
    bl = cv2.GaussianBlur(img, (0, 0), 1.4)
    return cv2.addWeighted(img, 1.45, bl, -.45, 0)

def crop(img, w=W, h=H):
    ih, iw = img.shape[:2]; s = max(w / iw, h / ih)
    img = cv2.resize(img, (math.ceil(iw * s), math.ceil(ih * s)), interpolation=cv2.INTER_AREA if s < 1 else cv2.INTER_LANCZOS4)
    ih, iw = img.shape[:2]; x, y = (iw - w) // 2, (ih - h) // 2
    return enhance(img[y:y + h, x:x + w].copy())

def canvas(img):
    bgra = cv2.cvtColor(img, cv2.COLOR_BGR2BGRA)
    s = cairo.ImageSurface.create_for_data(memoryview(bgra.reshape(-1)), cairo.FORMAT_ARGB32, W, H); return bgra, s, cairo.Context(s)
def save(bgra, s, out): s.flush(); cv2.imwrite(out, cv2.cvtColor(bgra, cv2.COLOR_BGRA2BGR), [cv2.IMWRITE_JPEG_QUALITY, 94])

def navy_fade(ctx, top, solid):
    """solid navy from `solid` down to the bottom, fading to clear at `top`"""
    g = cairo.LinearGradient(0, top, 0, solid)
    g.add_color_stop_rgba(0, *NAVY, 0); g.add_color_stop_rgba(.45, *NAVY, .55); g.add_color_stop_rgba(.8, *NAVY, .9); g.add_color_stop_rgba(1, *NAVY, 1)
    ctx.set_source(g); ctx.rectangle(0, top, W, solid - top); ctx.fill()
    ctx.set_source_rgba(*NAVY, 1); ctx.rectangle(0, solid, W, H - solid); ctx.fill()
def top_fade(ctx, h=240, a=.5):
    g = cairo.LinearGradient(0, 0, 0, h); g.add_color_stop_rgba(0, *NAVY, a); g.add_color_stop_rgba(1, *NAVY, 0)
    ctx.set_source(g); ctx.rectangle(0, 0, W, h); ctx.fill()

def chip(ctx, x, y, h, label, icon=None, bg=(1, 1, 1), ba=.12, fg=WHITE, size=28, border=True):
    font(ctx, size, 'Poppins', True); pad = h * .42; iw = h * .62 if icon else 0
    w = pad * 2 + iw + (h * .22 if icon else 0) + tw(ctx, label)
    ctx.set_source_rgba(*bg, ba); rrect(ctx, x, y, w, h, h / 2); ctx.fill()
    if border: ctx.set_source_rgba(1, 1, 1, .22); ctx.set_line_width(1.5); rrect(ctx, x + .75, y + .75, w - 1.5, h - 1.5, h / 2 - .75); ctx.stroke()
    cx = x + pad
    if icon: icon(ctx, cx, y + (h - iw) / 2, iw, fg); cx += iw + h * .22
    text(ctx, label, cx, y + h / 2 + size * .36, fg); return w

def spec_chips(ctx, x, y, h, L, size=28):
    for ic, v, word in ((icon_bed, L['beds'], 'bed'), (icon_bath, L['baths'], 'bath'), (icon_car, L['cars'], 'car')):
        if v in (None, '', 0, '0'): continue
        x += chip(ctx, x, y, h, '%s %s' % (v, word), ic, size=size) + 14
    return x

def wrap(ctx, s, maxw):
    lines = ['']
    for w_ in s.split():
        t = (lines[-1] + ' ' + w_).strip()
        if tw(ctx, t) > maxw and lines[-1]: lines.append(w_)
        else: lines[-1] = t
    return lines

def shadow_text(ctx, s, x, y, col, a=.45, d=3):
    ctx.set_source_rgba(0, 0, 0, a); ctx.move_to(x + d * .6, y + d); ctx.show_text(s); text(ctx, s, x, y, col)

def pill_r(ctx, s, xr, y, size, bg, fg):
    font(ctx, size, 'Poppins', True); w = tw(ctx, s) + size * 1.3; h = size * 1.9
    ctx.set_source_rgba(*bg, 1); rrect(ctx, xr - w, y, w, h, h / 2); ctx.fill(); text(ctx, s, xr - w + size * .65, y + h / 2 + size * .36, fg); return w

# ---------------- STYLE A: full-bleed photo, deep navy fade, glass chips ----------------
def A_cover(img, L, out):
    bgra, s, ctx = canvas(crop(img))
    top_fade(ctx, 260, .55); navy_fade(ctx, H - 900, H - SAFE - 120)
    logo(ctx, 64, 122, 76)
    pill_r(ctx, L['tag'], W - 60, 66, 30, TURQ, NAVY)
    y0 = H - SAFE - 410
    font(ctx, 26, 'JetBrains Mono', True); text(ctx, L['kicker'].upper(), 66, y0, TURQ)
    font(ctx, 70, 'Poppins', True); lines = wrap(ctx, L['headline'], W - 130); y = y0 + 84
    for ln in lines: shadow_text(ctx, ln, 64, y, WHITE); y += 80
    font(ctx, 32, 'Figtree', False); text(ctx, L['sub'], 64, y - 14, (.86, .9, .94)); y += 44
    x = spec_chips(ctx, 64, y, 62, L)
    for ft in L.get('coverFeat', [])[:2]:
        x += chip(ctx, x, y, 62, ft, bg=TURQ, ba=.22, size=26) + 14
    yb = H - SAFE - 92
    ctx.set_source_rgba(1, 1, 1, .14); ctx.rectangle(64, yb - 26, W - 128, 1.5); ctx.fill()
    font(ctx, 40, 'Poppins', True); pw = tw(ctx, L['price']) + 52
    ctx.set_source_rgba(*YEL, 1); rrect(ctx, 64, yb, pw, 74, 37); ctx.fill(); text(ctx, L['price'], 90, yb + 51, NAVY)
    if L.get('avail'):
        font(ctx, 26, 'Figtree', True); text(ctx, L['avail'], 64 + pw + 24, yb + 47, (.86, .9, .94))
    site(ctx, W - 64, yb + 52, 42)
    font(ctx, 20, 'JetBrains Mono', True); t = 'FREE TO LIST · FREE TO MESSAGE'; text(ctx, t, W / 2 - tw(ctx, t) / 2, H - SAFE + 70, (.6, .68, .78))
    save(bgra, s, out)

def A_slide(img, L, out, k, n):
    bgra, s, ctx = canvas(crop(img))
    top_fade(ctx, 240, .55); navy_fade(ctx, H - 560, H - SAFE - 20)
    logo(ctx, 64, 112, 60)
    font(ctx, 24, 'JetBrains Mono', True); t = '%d / %d' % (k, n); w = tw(ctx, t) + 32
    ctx.set_source_rgba(*NAVY, .7); rrect(ctx, W - 60 - w, 70, w, 46, 23); ctx.fill(); text(ctx, t, W - 60 - w + 16, 101, WHITE)
    yb = H - SAFE - 100
    f = (L.get('slides') or [None] * 20)[k - 1] or {}
    if f:
        font(ctx, 24, 'JetBrains Mono', True); text(ctx, f.get('k', '').upper(), 66, yb - 104, TURQ)
        font(ctx, 46, 'Poppins', True); shadow_text(ctx, f.get('t', ''), 64, yb - 42, WHITE, .35)
    spec_chips(ctx, 64, yb, 58, L, 26)
    site(ctx, W - 64, yb + 40, 38)
    save(bgra, s, out)

# ---------------- STYLE B: photo on top, navy info panel with rounded top + accent ----------------
PB = 790   # panel top on the cover
def B_cover(img, L, out):
    bgra, s, ctx = canvas(np.zeros((H, W, 3), np.uint8))
    ph = crop(img, W, PB + 60); bgra[:PB + 60, :, :3] = ph
    top_fade(ctx, 240, .5)
    ctx.set_source_rgba(*NAVY, 1); rrect(ctx, 0, PB, W, H - PB + 60, 44); ctx.fill()
    ctx.set_source_rgba(*TURQ, 1); rrect(ctx, 64, PB + 34, 84, 8, 4); ctx.fill()
    logo(ctx, 64, 122, 76); pill_r(ctx, L['tag'], W - 60, 66, 30, TURQ, NAVY)
    # price tag floating on the photo edge
    font(ctx, 42, 'Poppins', True); pw = tw(ctx, L['price']) + 56
    ctx.set_source_rgba(0, 0, 0, .25); rrect(ctx, W - 64 - pw + 4, PB - 44 + 8, pw, 84, 42); ctx.fill()
    ctx.set_source_rgba(*YEL, 1); rrect(ctx, W - 64 - pw, PB - 44, pw, 84, 42); ctx.fill(); text(ctx, L['price'], W - 64 - pw + 28, PB + 13, NAVY)
    font(ctx, 62, 'Poppins', True); y = PB + 120
    for ln in wrap(ctx, L['headline'], W - 128)[:2]: text(ctx, ln, 64, y, WHITE); y += 70
    font(ctx, 30, 'Figtree', False); text(ctx, L['sub'] + ('  ·  ' + L['avail'] if L.get('avail') else ''), 64, y - 10, (.78, .84, .9))
    x = spec_chips(ctx, 64, y + 22, 60, L)
    for ft in L.get('coverFeat', [])[:1]:
        x += chip(ctx, x, y + 22, 60, ft, bg=TURQ, ba=.22, size=26) + 14
    ctx.set_source_rgba(1, 1, 1, .12); ctx.rectangle(64, y + 108, W - 128, 1.5); ctx.fill()
    site(ctx, W - 64, y + 168, 40)
    font(ctx, 20, 'JetBrains Mono', True); text(ctx, 'FREE TO LIST · FREE TO MESSAGE', 66, y + 162, (.6, .68, .78))
    save(bgra, s, out)

def B_slide(img, L, out, k, n):
    bgra, s, ctx = canvas(crop(img))
    top_fade(ctx, 220, .5)
    logo(ctx, 64, 112, 60)
    font(ctx, 24, 'JetBrains Mono', True); t = '%d / %d' % (k, n); w = tw(ctx, t) + 32
    ctx.set_source_rgba(*NAVY, .7); rrect(ctx, W - 60 - w, 70, w, 46, 23); ctx.fill(); text(ctx, t, W - 60 - w + 16, 101, WHITE)
    # floating navy bar, lifted clear of the caption area
    f = (L.get('slides') or [None] * 20)[k - 1] or {}
    bx, bw = 40, W - 80; bh = 236 if f else 120; by = H - SAFE - bh - 20
    ctx.set_source_rgba(0, 0, 0, .25); rrect(ctx, bx + 4, by + 8, bw, bh, 30); ctx.fill()
    ctx.set_source_rgba(*NAVY, .94); rrect(ctx, bx, by, bw, bh, 30); ctx.fill()
    ctx.set_source_rgba(*TURQ, 1); rrect(ctx, bx, by + 28, 8, bh - 56, 4); ctx.fill()
    if f:
        font(ctx, 21, 'JetBrains Mono', True); text(ctx, f.get('k', '').upper(), bx + 36, by + 54, TURQ)
        font(ctx, 42, 'Poppins', True); text(ctx, f.get('t', ''), bx + 34, by + 106, WHITE)
        ctx.set_source_rgba(1, 1, 1, .12); ctx.rectangle(bx + 34, by + 132, bw - 68, 1.5); ctx.fill()
    spec_chips(ctx, bx + 34, by + bh - 90, 60, L, 26)
    site(ctx, bx + bw - 34, by + bh - 46, 36)
    save(bgra, s, out)

if __name__ == '__main__':
    L = json.load(open(sys.argv[1])); style = sys.argv[2]; od = sys.argv[3]
    imgs = [cv2.imread(p) for p in L['photos'][:10]]; n = len(imgs)
    cov, sl = (A_cover, A_slide) if style == 'A' else (B_cover, B_slide)
    cov(imgs[0], L, '%s/01.jpg' % od)
    for i in range(1, n): sl(imgs[i], L, '%s/%02d.jpg' % (od, i + 1), i + 1, n)
    print(style, n)
