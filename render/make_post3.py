"""MateHaus listing carousel — final Style A (v3). 1080x1350 for Facebook + Instagram."""
import sys, json, math, cv2, numpy as np, cairocffi as cairo
from make_post import W, H, NAVY, TURQ, BEIGE, YEL, WHITE, font, tw, text, rrect, logo, site, icon_bed, icon_bath, icon_car
from make_post2 import crop, canvas, save, top_fade, pill_r, shadow_text, wrap

BOT = 64   # bottom margin (kept small; everything readable)

def fade(ctx, top, solid):
    g = cairo.LinearGradient(0, top, 0, solid)
    for p, a in ((0, 0), (.35, .45), (.7, .85), (1, .97)): g.add_color_stop_rgba(p, *NAVY, a)
    ctx.set_source(g); ctx.rectangle(0, top, W, solid - top); ctx.fill()
    ctx.set_source_rgba(*NAVY, .97); ctx.rectangle(0, solid, W, H - solid); ctx.fill()

# ---------------- line icons (all fit an s x s box) ----------------
def _pen(ctx, s, col): ctx.set_source_rgba(*col, 1); ctx.set_line_width(max(2, s * .085)); ctx.set_line_cap(cairo.LINE_CAP_ROUND); ctx.set_line_join(cairo.LINE_JOIN_ROUND)
def i_pool(ctx, x, y, s, c):
    _pen(ctx, s, c)
    for k in range(3):
        yy = y + s * (.35 + k * .25); ctx.move_to(x, yy)
        for j in range(4): ctx.curve_to(x + s * (j * .25 + .06), yy - s * .1, x + s * (j * .25 + .19), yy + s * .1, x + s * (j * .25 + .25), yy)
        ctx.stroke()
def i_bbq(ctx, x, y, s, c):
    _pen(ctx, s, c); ctx.move_to(x + s * .1, y + s * .35); ctx.line_to(x + s * .9, y + s * .35)
    ctx.arc_negative(x + s * .5, y + s * .35, s * .4, 0, math.pi); ctx.stroke()
    ctx.move_to(x + s * .35, y + s * .72); ctx.line_to(x + s * .25, y + s); ctx.stroke(); ctx.move_to(x + s * .65, y + s * .72); ctx.line_to(x + s * .75, y + s); ctx.stroke()
    for xx in (.35, .5, .65): ctx.move_to(x + s * xx, y + s * .2); ctx.line_to(x + s * xx, y); ctx.stroke()
def i_dish(ctx, x, y, s, c):
    _pen(ctx, s, c); rrect(ctx, x + s * .12, y, s * .76, s, s * .1); ctx.stroke(); ctx.move_to(x + s * .12, y + s * .28); ctx.line_to(x + s * .88, y + s * .28); ctx.stroke()
    for xx in (.3, .5): ctx.new_sub_path(); ctx.arc(x + s * xx, y + s * .14, s * .035, 0, 7); ctx.fill()
    ctx.new_sub_path(); ctx.arc(x + s * .5, y + s * .64, s * .2, 0, 7); ctx.stroke()
def i_stone(ctx, x, y, s, c):
    _pen(ctx, s, c); rrect(ctx, x, y + s * .3, s, s * .18, s * .05); ctx.stroke()
    ctx.move_to(x + s * .1, y + s * .48); ctx.line_to(x + s * .1, y + s); ctx.line_to(x + s * .9, y + s); ctx.line_to(x + s * .9, y + s * .48); ctx.stroke()
    ctx.move_to(x + s * .5, y + s * .48); ctx.line_to(x + s * .5, y + s); ctx.stroke()
    ctx.move_to(x + s * .3, y + s * .3); ctx.line_to(x + s * .3, y + s * .05); ctx.line_to(x + s * .45, y + s * .05); ctx.stroke()
def i_snow(ctx, x, y, s, c):
    _pen(ctx, s, c); cx, cy, r = x + s / 2, y + s / 2, s * .48
    for k in range(3):
        a = k * math.pi / 3; dx, dy = math.cos(a) * r, math.sin(a) * r
        ctx.move_to(cx - dx, cy - dy); ctx.line_to(cx + dx, cy + dy); ctx.stroke()
        for sg in (1, -1):
            bx, by = cx + sg * dx * .62, cy + sg * dy * .62
            for t in (.5, -.5):
                ctx.move_to(bx, by); ctx.line_to(bx + sg * math.cos(a + t * 2) * s * .14, by + sg * math.sin(a + t * 2) * s * .14); ctx.stroke()
def i_sofa(ctx, x, y, s, c):
    _pen(ctx, s, c); rrect(ctx, x + s * .15, y + s * .2, s * .7, s * .38, s * .08); ctx.stroke()
    rrect(ctx, x, y + s * .45, s, s * .3, s * .1); ctx.stroke()
    ctx.move_to(x + s * .12, y + s * .75); ctx.line_to(x + s * .12, y + s * .92); ctx.stroke(); ctx.move_to(x + s * .88, y + s * .75); ctx.line_to(x + s * .88, y + s * .92); ctx.stroke()
def i_balcony(ctx, x, y, s, c):
    _pen(ctx, s, c); ctx.move_to(x, y + s * .35); ctx.line_to(x + s, y + s * .35); ctx.stroke(); ctx.move_to(x, y + s); ctx.line_to(x + s, y + s); ctx.stroke()
    for k in range(5): xx = x + s * (.1 + k * .2); ctx.move_to(xx, y + s * .35); ctx.line_to(xx, y + s); ctx.stroke()
    ctx.new_sub_path(); ctx.arc(x + s * .78, y + s * .1, s * .1, 0, 7); ctx.stroke()
def i_robe(ctx, x, y, s, c):
    _pen(ctx, s, c); rrect(ctx, x + s * .1, y, s * .8, s, s * .06); ctx.stroke(); ctx.move_to(x + s * .5, y); ctx.line_to(x + s * .5, y + s); ctx.stroke()
    ctx.move_to(x + s * .4, y + s * .45); ctx.line_to(x + s * .4, y + s * .6); ctx.stroke(); ctx.move_to(x + s * .6, y + s * .45); ctx.line_to(x + s * .6, y + s * .6); ctx.stroke()
def i_fan(ctx, x, y, s, c):
    _pen(ctx, s, c); cx, cy = x + s / 2, y + s * .45
    ctx.move_to(cx, y); ctx.line_to(cx, cy); ctx.stroke()
    for a in (0, 2.09, 4.19):
        ctx.save(); ctx.translate(cx, cy); ctx.rotate(a); ctx.scale(1, .32); ctx.new_sub_path(); ctx.arc(s * .27, 0, s * .23, 0, 7); ctx.restore(); ctx.stroke()
def i_bag(ctx, x, y, s, c):
    _pen(ctx, s, c); rrect(ctx, x + s * .12, y + s * .3, s * .76, s * .7, s * .08); ctx.stroke()
    ctx.new_sub_path(); ctx.arc(x + s * .5, y + s * .3, s * .2, math.pi, 0); ctx.stroke()
def i_cup(ctx, x, y, s, c):
    _pen(ctx, s, c); ctx.move_to(x + s * .08, y + s * .35); ctx.line_to(x + s * .72, y + s * .35); ctx.line_to(x + s * .66, y + s * .9)
    ctx.line_to(x + s * .14, y + s * .9); ctx.close_path(); ctx.stroke(); ctx.new_sub_path(); ctx.arc(x + s * .78, y + s * .55, s * .13, -1.4, 1.4); ctx.stroke()
    ctx.move_to(x + s * .3, y + s * .05); ctx.line_to(x + s * .3, y + s * .2); ctx.stroke(); ctx.move_to(x + s * .48, y + s * .05); ctx.line_to(x + s * .48, y + s * .2); ctx.stroke()
def i_bus(ctx, x, y, s, c):
    _pen(ctx, s, c); rrect(ctx, x + s * .1, y, s * .8, s * .82, s * .12); ctx.stroke(); ctx.move_to(x + s * .1, y + s * .45); ctx.line_to(x + s * .9, y + s * .45); ctx.stroke()
    for xx in (.28, .72): ctx.new_sub_path(); ctx.arc(x + s * xx, y + s * .65, s * .05, 0, 7); ctx.fill()
    ctx.move_to(x + s * .25, y + s * .82); ctx.line_to(x + s * .25, y + s); ctx.stroke(); ctx.move_to(x + s * .75, y + s * .82); ctx.line_to(x + s * .75, y + s); ctx.stroke()
def i_shower(ctx, x, y, s, c):
    _pen(ctx, s, c); ctx.move_to(x + s * .15, y + s); ctx.line_to(x + s * .15, y + s * .12); ctx.line_to(x + s * .55, y + s * .12); ctx.line_to(x + s * .55, y + s * .25); ctx.stroke()
    ctx.move_to(x + s * .35, y + s * .38); ctx.line_to(x + s * .75, y + s * .38); ctx.arc_negative(x + s * .55, y + s * .38, s * .2, 0, math.pi); ctx.stroke()
    for xx, yy in ((.42, .55), (.55, .6), (.68, .55), (.48, .75), (.62, .75)): ctx.new_sub_path(); ctx.arc(x + s * xx, y + s * yy, s * .035, 0, 7); ctx.fill()
def i_garage(ctx, x, y, s, c):
    _pen(ctx, s, c); ctx.move_to(x, y + s); ctx.line_to(x, y + s * .35); ctx.line_to(x + s * .5, y); ctx.line_to(x + s, y + s * .35); ctx.line_to(x + s, y + s); ctx.stroke()
    for yy in (.5, .65, .8): ctx.move_to(x + s * .22, y + s * yy); ctx.line_to(x + s * .78, y + s * yy); ctx.stroke()
    ctx.move_to(x + s * .22, y + s * .5); ctx.line_to(x + s * .22, y + s); ctx.stroke(); ctx.move_to(x + s * .78, y + s * .5); ctx.line_to(x + s * .78, y + s); ctx.stroke()
def i_pin(ctx, x, y, s, c):
    _pen(ctx, s, c); ctx.move_to(x + s * .5, y + s); ctx.curve_to(x + s * .1, y + s * .55, x + s * .12, y + s * .1, x + s * .5, y + s * .05)
    ctx.curve_to(x + s * .88, y + s * .1, x + s * .9, y + s * .55, x + s * .5, y + s); ctx.stroke(); ctx.new_sub_path(); ctx.arc(x + s * .5, y + s * .4, s * .13, 0, 7); ctx.stroke()
def i_cal(ctx, x, y, s, c):
    _pen(ctx, s, c); rrect(ctx, x + s * .05, y + s * .12, s * .9, s * .85, s * .1); ctx.stroke(); ctx.move_to(x + s * .05, y + s * .38); ctx.line_to(x + s * .95, y + s * .38); ctx.stroke()
    for xx in (.3, .7): ctx.move_to(x + s * xx, y); ctx.line_to(x + s * xx, y + s * .22); ctx.stroke()
ICONS = dict(pool=i_pool, bbq=i_bbq, dish=i_dish, stone=i_stone, aircon=i_snow, living=i_sofa, balcony=i_balcony, robe=i_robe, fan=i_fan,
             shops=i_bag, cafe=i_cup, transport=i_bus, shower=i_shower, bath=icon_bath, garage=i_garage, bed=icon_bed, car=icon_car, pin=i_pin, cal=i_cal)

def fchip(ctx, x, y, h, label, icon=None, size=28, accent=False):
    """glass chip with turquoise icon disc"""
    font(ctx, size, 'Poppins', True); d = h - 12 if icon else 0; w = (h * .18 + d + h * .26 if icon else h * .45) + tw(ctx, label) + h * .45
    ctx.set_source_rgba(*(TURQ if accent else (1, 1, 1)), .22 if accent else .13); rrect(ctx, x, y, w, h, h / 2); ctx.fill()
    ctx.set_source_rgba(1, 1, 1, .24); ctx.set_line_width(1.5); rrect(ctx, x + .75, y + .75, w - 1.5, h - 1.5, h / 2 - .75); ctx.stroke()
    cx = x + h * .45
    if icon:
        cx = x + 6; ctx.set_source_rgba(*TURQ, 1); ctx.new_sub_path(); ctx.arc(cx + d / 2, y + h / 2, d / 2, 0, 7); ctx.fill()
        ICONS[icon](ctx, cx + d * .24, y + 6 + d * .24, d * .52, NAVY); cx += d + h * .26
    text(ctx, label, cx, y + h / 2 + size * .36, WHITE); return w

def chip_rows(ctx, x0, y0, h, items, maxw, size=28, gap=14):
    """lays chips left to right, wraps; returns rows used. measured first so rows can be bottom-aligned"""
    font(ctx, size, 'Poppins', True); rows = [[]]; xw = 0
    for it in items:
        d = h - 12 if it.get('i') else 0
        w = (h * .18 + d + h * .26 if it.get('i') else h * .45) + tw(ctx, it['t']) + h * .45
        if rows[-1] and xw + w > maxw: rows.append([]); xw = 0
        rows[-1].append(it); xw += w + gap
    y = y0 - (len(rows) - 1) * (h + 12)
    for r in rows:
        x = x0
        for it in r: x += fchip(ctx, x, y, h, it['t'], it.get('i'), size, it.get('a', False)) + gap
        y += h + 12
    return len(rows)

def cover(img, L, out):
    bgra, s, ctx = canvas(crop(img))
    top_fade(ctx, 250, .5); fade(ctx, H - 780, H - 170)
    logo(ctx, 64, 122, 76); pill_r(ctx, L['tag'], W - 60, 66, 30, TURQ, NAVY)
    yb = H - BOT - 80                                  # price row top
    font(ctx, 40, 'Poppins', True); pw = tw(ctx, L['price']) + 52
    ctx.set_source_rgba(*YEL, 1); rrect(ctx, 64, yb, pw, 76, 38); ctx.fill(); text(ctx, L['price'], 90, yb + 52, NAVY)
    site(ctx, W - 64, yb + 40, 42)
    font(ctx, 24, 'JetBrains Mono', True); c = 'Search: %s' % L['code']; text(ctx, c, W - 64 - tw(ctx, c), yb + 76, TURQ)
    ctx.set_source_rgba(1, 1, 1, .14); ctx.rectangle(64, yb - 24, W - 128, 1.5); ctx.fill()
    chips = [dict(i=k, t='%s %s' % (L.get(f) if float(L.get(f) or 0) % 1 else int(float(L.get(f) or 0)), k)) for k, f in (('bed', 'beds'), ('bath', 'baths'), ('car', 'cars')) if float(L.get(f) or 0) > 0] + \
            [dict(i=f['i'], t=f['t'], a=True) for f in L.get('coverFeat', [])]
    yc = yb - 24 - 26 - 62
    n = chip_rows(ctx, 64, yc, 62, chips, W - 128, 26)
    ytop = yc - (n - 1) * 74
    font(ctx, 30, 'Figtree', False)
    ipin = ytop - 40; i_pin(ctx, 64, ipin - 26, 30, TURQ); text(ctx, L['addr'], 106, ipin, (.88, .91, .95))
    if L.get('avail'):
        aw = tw(ctx, L['addr']) + 106 + 34; i_cal(ctx, aw, ipin - 26, 30, TURQ); text(ctx, L['avail'], aw + 42, ipin, (.88, .91, .95))
    font(ctx, 72, 'Poppins', True); lines = wrap(ctx, L['headline'], W - 128)
    y = ipin - 62 - (len(lines) - 1) * 80
    for ln in lines: shadow_text(ctx, ln, 64, y, WHITE, .5); y += 80
    font(ctx, 24, 'JetBrains Mono', True); kx = 64; ky = ipin - 62 - (len(lines) - 1) * 80 - 82
    ctx.set_source_rgba(*TURQ, 1); rrect(ctx, kx, ky - 17, 34, 6, 3); ctx.fill(); text(ctx, L['kicker'].upper(), kx + 48, ky - 8, TURQ)
    save(bgra, s, out)

def slide(img, L, out, k, n):
    bgra, s, ctx = canvas(crop(img))
    top_fade(ctx, 230, .5); fade(ctx, H - 470, H - 110)
    logo(ctx, 64, 112, 60)
    f = (L['slides'][k - 1] if k - 1 < len(L['slides']) else None) or {'chips': []}
    f.setdefault('chips', [])
    yb = H - BOT - 6                                   # bottom line baseline
    font(ctx, 26, 'Figtree', True); ctx_line = '%s  ·  %s' % (L['headline'], L['price'])
    text(ctx, ctx_line, 64, yb - 36, (.8, .86, .92))
    font(ctx, 24, 'JetBrains Mono', True); text(ctx, 'Search: %s' % L['code'], 64, yb, TURQ)
    site(ctx, W - 64, yb - 14, 38)
    ctx.set_source_rgba(1, 1, 1, .14); ctx.rectangle(64, yb - 86, W - 128, 1.5); ctx.fill()
    yc = yb - 86 - 24 - 64
    nrow = chip_rows(ctx, 64, yc, 64, f['chips'], W - 128, 27)
    ky = yc - (nrow - 1) * 76 - 28
    if f.get('t'): font(ctx, 46, 'Poppins', True); shadow_text(ctx, f['t'], 64, ky, WHITE, .45)
    if f.get('k'): font(ctx, 23, 'JetBrains Mono', True); ctx.set_source_rgba(*TURQ, 1); rrect(ctx, 64, ky - 72, 30, 6, 3); ctx.fill(); text(ctx, f['k'].upper(), 106, ky - 63, TURQ)
    save(bgra, s, out)

if __name__ == '__main__':
    L = json.load(open(sys.argv[1])); od = sys.argv[2]
    imgs = [cv2.imread(p) for p in L['photos'][:10]]; n = len(imgs)
    cover(imgs[0], L, '%s/01.jpg' % od)
    for i in range(1, n): slide(imgs[i], L, '%s/%02d.jpg' % (od, i + 1), i + 1, n)
    print('made', n)
