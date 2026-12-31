"""MateHaus listing carousel: cover + up to 9 photo slides, 1080x1350 (4:5) for Facebook and Instagram."""
import sys, json, math, glob, cv2, numpy as np, cairocffi as cairo

W, H = 1080, 1350
NAVY = (0x12/255, 0x1F/255, 0x30/255); TURQ = (0x69/255, 0xD2/255, 0xC8/255)
BEIGE = (0xFF/255, 0xF8/255, 0xF3/255); YEL = (0xFF/255, 0xCE/255, 0x70/255); WHITE = (1, 1, 1)

def cover_crop(img):
    h, w = img.shape[:2]; s = max(W / w, H / h)
    img = cv2.resize(img, (math.ceil(w * s), math.ceil(h * s)), interpolation=cv2.INTER_AREA if s < 1 else cv2.INTER_CUBIC)
    h, w = img.shape[:2]; x, y = (w - W) // 2, (h - H) // 2
    return img[y:y + H, x:x + W].copy()

def font(ctx, size, fam='Poppins', bold=True):
    ctx.select_font_face(fam, cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD if bold else cairo.FONT_WEIGHT_NORMAL); ctx.set_font_size(size)
def tw(ctx, s): return ctx.text_extents(s)[4]
def text(ctx, s, x, y, col, a=1):
    ctx.set_source_rgba(*col, a); ctx.move_to(x, y); ctx.show_text(s)
def rrect(ctx, x, y, w, h, r):
    ctx.new_sub_path(); ctx.arc(x + w - r, y + r, r, -math.pi/2, 0); ctx.arc(x + w - r, y + h - r, r, 0, math.pi/2)
    ctx.arc(x + r, y + h - r, r, math.pi/2, math.pi); ctx.arc(x + r, y + r, r, math.pi, 1.5*math.pi); ctx.close_path()
def grad(ctx, y0, y1, a0, a1):
    g = cairo.LinearGradient(0, y0, 0, y1); g.add_color_stop_rgba(0, *NAVY, a0); g.add_color_stop_rgba(1, *NAVY, a1)
    ctx.set_source(g); ctx.rectangle(0, min(y0, y1), W, abs(y1 - y0)); ctx.fill()

def logo(ctx, x, y, size):
    font(ctx, size); m = tw(ctx, 'mate')
    ctx.set_source_rgba(0, 0, 0, .35); ctx.move_to(x + 2, y + 3); ctx.show_text('matehaus')
    text(ctx, 'mate', x, y, BEIGE); text(ctx, 'haus', x + m, y, TURQ)

def site(ctx, xr, y, size):
    """matehaus.com.au in the logo style, right-aligned at xr: mate beige, haus turquoise, .com.au beige"""
    font(ctx, size); a, b, c = tw(ctx, 'mate'), tw(ctx, 'haus'), tw(ctx, '.com.au'); x = xr - (a + b + c)
    ctx.set_source_rgba(0, 0, 0, .35); ctx.move_to(x + 2, y + 3); ctx.show_text('matehaus.com.au')
    text(ctx, 'mate', x, y, BEIGE); text(ctx, 'haus', x + a, y, TURQ); text(ctx, '.com.au', x + a + b, y, BEIGE)

def pill(ctx, s, x, y, size, bg, fg, right=False):
    font(ctx, size); w = tw(ctx, s) + size * 1.3; h = size * 1.9
    if right: x -= w
    ctx.set_source_rgba(*bg, 1); rrect(ctx, x, y, w, h, h / 2); ctx.fill()
    text(ctx, s, x + size * .65, y + h / 2 + size * .36, fg); return w

# --- simple line icons (stroke) ---
def icon_bed(ctx, x, y, s, col):
    ctx.set_source_rgba(*col, 1); ctx.set_line_width(s * .09); ctx.set_line_cap(cairo.LINE_CAP_ROUND); ctx.set_line_join(cairo.LINE_JOIN_ROUND)
    ctx.move_to(x, y + s * .15); ctx.line_to(x, y + s * .9); ctx.stroke()                       # head post
    ctx.move_to(x, y + s * .62); ctx.line_to(x + s, y + s * .62); ctx.line_to(x + s, y + s * .9); ctx.stroke()  # frame
    rrect(ctx, x + s * .08, y + s * .35, s * .3, s * .2, s * .07); ctx.stroke()                  # pillow
    ctx.move_to(x + s * .45, y + s * .62); ctx.line_to(x + s * .45, y + s * .42); ctx.line_to(x + s * .85, y + s * .42)
    ctx.arc(x + s * .85, y + s * .52, s * .1, -math.pi/2, 0); ctx.line_to(x + s * .95, y + s * .62); ctx.stroke()  # blanket
def icon_bath(ctx, x, y, s, col):
    ctx.set_source_rgba(*col, 1); ctx.set_line_width(s * .09); ctx.set_line_cap(cairo.LINE_CAP_ROUND); ctx.set_line_join(cairo.LINE_JOIN_ROUND)
    ctx.move_to(x, y + s * .5); ctx.line_to(x + s, y + s * .5); ctx.stroke()
    ctx.move_to(x + s * .08, y + s * .5); ctx.line_to(x + s * .12, y + s * .7)
    ctx.arc_negative(x + s * .3, y + s * .7, s * .18, math.pi, math.pi/2); ctx.line_to(x + s * .7, y + s * .88)
    ctx.arc_negative(x + s * .7, y + s * .7, s * .18, math.pi/2, 0); ctx.line_to(x + s * .92, y + s * .5); ctx.stroke()
    ctx.move_to(x + s * .25, y + s * .9); ctx.line_to(x + s * .2, y + s); ctx.stroke(); ctx.move_to(x + s * .75, y + s * .9); ctx.line_to(x + s * .8, y + s); ctx.stroke()
    ctx.move_to(x + s * .18, y + s * .5); ctx.line_to(x + s * .18, y + s * .12); ctx.arc(x + s * .3, y + s * .12, s * .12, math.pi, 0); ctx.stroke()  # tap
def icon_car(ctx, x, y, s, col):
    ctx.set_source_rgba(*col, 1); ctx.set_line_width(s * .09); ctx.set_line_cap(cairo.LINE_CAP_ROUND); ctx.set_line_join(cairo.LINE_JOIN_ROUND)
    ctx.move_to(x + s * .05, y + s * .78); ctx.line_to(x + s * .05, y + s * .55); ctx.line_to(x + s * .18, y + s * .5)
    ctx.line_to(x + s * .3, y + s * .25); ctx.line_to(x + s * .7, y + s * .25); ctx.line_to(x + s * .82, y + s * .5)
    ctx.line_to(x + s * .95, y + s * .55); ctx.line_to(x + s * .95, y + s * .78); ctx.close_path(); ctx.stroke()
    ctx.move_to(x + s * .18, y + s * .5); ctx.line_to(x + s * .82, y + s * .5); ctx.stroke()
    for cx in (.27, .73):
        ctx.new_sub_path(); ctx.arc(x + s * cx, y + s * .8, s * .1, 0, 2 * math.pi); ctx.stroke()

def specs(ctx, x, y, size, L, col=WHITE):
    """icons with numbers: bed, bath, car. returns end x"""
    font(ctx, size, 'Poppins', True)
    for fn, v in ((icon_bed, L['beds']), (icon_bath, L['baths']), (icon_car, L['cars'])):
        if v in (None, '', 0, '0'): continue
        fn(ctx, x, y - size * .95, size * 1.05, col); x += size * 1.35
        text(ctx, str(v), x, y, col); x += tw(ctx, str(v)) + size * 1.1
    return x

def surface(img):
    bgra = cv2.cvtColor(img, cv2.COLOR_BGR2BGRA)
    s = cairo.ImageSurface.create_for_data(memoryview(bgra.reshape(-1)), cairo.FORMAT_ARGB32, W, H); return bgra, s, cairo.Context(s)

def cover(img, L, out):
    bgra, s, ctx = surface(cover_crop(img))
    grad(ctx, 0, 260, .55, 0)
    grad(ctx, H - 560, H, 0, .96)
    logo(ctx, 64, 118, 74)
    pill(ctx, L['tag'], W - 60, 62, 30, TURQ, NAVY, right=True)
    # title (wrap to 2 lines)
    font(ctx, 66); words = L['headline'].split(); lines = ['']
    for w_ in words:
        t = (lines[-1] + ' ' + w_).strip()
        if tw(ctx, t) > W - 128 and lines[-1]: lines.append(w_)
        else: lines[-1] = t
    y = H - 330 - (len(lines) - 1) * 76
    for ln in lines:
        ctx.set_source_rgba(0, 0, 0, .35); ctx.move_to(66, y + 3); ctx.show_text(ln); text(ctx, ln, 64, y, WHITE); y += 76
    font(ctx, 32, 'Figtree', False); text(ctx, L['sub'], 64, H - 250, (.88, .9, .93))
    specs(ctx, 64, H - 175, 38, L)
    if L.get('avail'): pill(ctx, L['avail'], W - 60, H - 214, 26, BEIGE, NAVY, right=True)
    pill(ctx, L['price'], 64, H - 118, 36, YEL, NAVY)
    site(ctx, W - 64, H - 70, 40)
    s.flush(); cv2.imwrite(out, cv2.cvtColor(bgra, cv2.COLOR_BGRA2BGR), [cv2.IMWRITE_JPEG_QUALITY, 92])

def slide(img, L, out, k, n):
    bgra, s, ctx = surface(cover_crop(img))
    grad(ctx, 0, 230, .55, 0)
    grad(ctx, H - 230, H, 0, .9)
    logo(ctx, 64, 110, 58)
    font(ctx, 24, 'JetBrains Mono', True); t = '%d / %d' % (k, n)
    ctx.set_source_rgba(*NAVY, .65); w = tw(ctx, t) + 30; rrect(ctx, W - 60 - w, 66, w, 46, 23); ctx.fill(); text(ctx, t, W - 60 - w + 15, 97, WHITE)
    specs(ctx, 64, H - 66, 34, L)
    site(ctx, W - 64, H - 66, 38)
    s.flush(); cv2.imwrite(out, cv2.cvtColor(bgra, cv2.COLOR_BGRA2BGR), [cv2.IMWRITE_JPEG_QUALITY, 92])

if __name__ == '__main__':
    L = json.load(open(sys.argv[1])); src = L['photos'][:10]; n = len(src)
    imgs = [cv2.imread(p) for p in src]
    cover(imgs[0], L, 'out/01.jpg')
    for i in range(1, n): slide(imgs[i], L, 'out/%02d.jpg' % (i + 1), i + 1, n)
    print('made', n)
