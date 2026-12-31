"""Story picture (1080x1920) from a listing's cover slide: blurred photo behind, the cover in the middle, the search line under it."""
import sys, os, cv2, numpy as np, cairocffi as cairo
sys.path.insert(0, os.path.dirname(__file__))
from make_post import NAVY, TURQ, BEIGE, WHITE, font, tw, text, rrect, site

SW, SH = 1080, 1920
def story(cover_path, n, out):
    cov = cv2.imread(cover_path)
    h, w = cov.shape[:2]; s = max(SW / w, SH / h)
    bg = cv2.resize(cov, (int(w * s) + 1, int(h * s) + 1)); y0 = (bg.shape[0] - SH) // 2; x0 = (bg.shape[1] - SW) // 2
    bg = cv2.GaussianBlur(bg[y0:y0 + SH, x0:x0 + SW], (0, 0), 28)
    bg = (bg.astype(np.float32) * .42 + np.array([48, 31, 18], np.float32) * .58).clip(0, 255).astype(np.uint8)
    cw, ch = 936, 1170; cx, cy = (SW - cw) // 2, 250
    bg[cy:cy + ch, cx:cx + cw] = cv2.resize(cov, (cw, ch), interpolation=cv2.INTER_AREA)
    bgra = cv2.cvtColor(bg, cv2.COLOR_BGR2BGRA)
    sf = cairo.ImageSurface.create_for_data(memoryview(bgra.reshape(-1)), cairo.FORMAT_ARGB32, SW, SH); ctx = cairo.Context(sf)
    ctx.set_source_rgba(1, 1, 1, .18); ctx.set_line_width(3); rrect(ctx, cx, cy, cw, ch, 6); ctx.stroke()
    t = 'Search %s on' % n; font(ctx, 46, 'Poppins', True); w1 = tw(ctx, t)
    text(ctx, t, (SW - w1) / 2, cy + ch + 130, WHITE)
    font(ctx, 58, 'Poppins', True); a, b, c = tw(ctx, 'mate'), tw(ctx, 'haus'), tw(ctx, '.com.au'); x = (SW - (a + b + c)) / 2
    site(ctx, x + a + b + c, cy + ch + 215, 58)
    sf.flush(); cv2.imwrite(out, cv2.cvtColor(bgra, cv2.COLOR_BGRA2BGR), [cv2.IMWRITE_JPEG_QUALITY, 92])

if __name__ == '__main__':
    story(sys.argv[1], sys.argv[2], sys.argv[3])
