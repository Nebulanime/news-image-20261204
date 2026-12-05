#!/usr/bin/env python3
"""The World in One Day -- Friday 4 December 2026 (entry v3).

A fresh front page drawn entirely with Pillow, built from scratch for
the replacement entry. Layout follows the winning front-page pattern
only (masthead, numbers strip, UTC timeline strip, 3 large + 12 small
drawn scenes, map panel, brief panel, date-check strip, status legend);
every sentence, number placement and illustration is written and drawn
here, from the verified 4 Dec 2026 UTC story lists in NEWS-20261204.md
and REFRESH-20261204.md.

43 stories in all: 15 drawn scenes + 28 briefs. Every one occurred or
broke on 4 Dec 2026 UTC. Grey-zone items are labelled as such in the
scene text (Kyiv mourning marks 2-3 Dec strikes; Papua toll covers days
of rioting and was announced Friday; Gonzalez landed 21:15 Caracas =
01:15 UTC Friday). Stories from other dates are named in the date-check
strip, not shown as news.

Deterministic: no network, no clock, no unseeded random. Two runs are
byte-identical. Output: entry.png (1024x1024, <= 1 MiB).
"""
import glob
import os
import shutil
import sys
import zipfile

HERE = os.path.dirname(os.path.abspath(__file__))


def _out_dir():
    d = os.environ.get("MAKEFUN_OUTPUT_DIR") or os.environ.get("OUTPUT_DIR")
    if d:
        return d
    if os.path.isdir("/output"):
        return "/output"
    return "."


def _fallback():
    # Last resort when Pillow cannot be loaded even from the vendored wheel:
    # copy the pre-rendered entry image (identical bytes to entry-v3.png).
    src = os.path.join(HERE, "vendor", "entry.png")
    dst = os.path.join(_out_dir(), "entry.png")
    if os.path.isfile(src):
        os.makedirs(os.path.dirname(dst) or ".", exist_ok=True)
        shutil.copyfile(src, dst)
        print("entry.png (fallback copy)", (1024, 1024))
        return True
    return False


try:
    from PIL import Image, ImageDraw, ImageFilter, ImageFont
except ImportError:
    _ok = False
    for whl in sorted(glob.glob(os.path.join(HERE, "vendor", "pillow-*.whl"))):
        dest = os.path.join("/tmp", "pillow-vendor")
        try:
            if not os.path.isdir(os.path.join(dest, "PIL")):
                shutil.rmtree(dest, ignore_errors=True)
                with zipfile.ZipFile(whl) as z:
                    z.extractall(dest)
            sys.path.insert(0, dest)
            from PIL import Image, ImageDraw, ImageFilter, ImageFont  # noqa: F401
            _ok = True
            break
        except Exception:
            continue
    if not _ok:
        if _fallback():
            sys.exit(0)
        print("Pillow is required (pip install Pillow)", file=sys.stderr)
        sys.exit(1)


# ---------------------------------------------------------------- palette
CREAM = (247, 241, 220)
PAPER = (250, 245, 228)
INK = (17, 17, 17)
SOFT = (90, 90, 80)
RED = (163, 18, 27)
BRICK = (178, 58, 32)
NAVY = (28, 48, 88)
BLUE = (27, 79, 138)
TEAL = (14, 94, 94)
SKY = (196, 214, 230)
LAND = (217, 196, 154)
YELLOW = (242, 194, 0)
ORANGE = (240, 120, 20)
GREY = (120, 120, 118)
GREEN = (28, 110, 60)
BROWN = (122, 74, 20)
CLAIMC = (176, 132, 0)
GOLD = (232, 178, 44)

W, H = 1024, 1024
M = 10

# ---------------------------------------------------------------- fonts
_FONT_DIRS = [
    "/usr/share/fonts/truetype/dejavu",
    os.path.join(HERE, "vendor", "fonts"),
    "/usr/share/fonts/truetype/liberation",
]


def _find_font(names):
    for d in _FONT_DIRS:
        for n in names:
            p = os.path.join(d, n)
            if os.path.isfile(p):
                return p
    return None


def font(kind, size):
    if kind == "serif":
        names = ["DejaVuSerif.ttf", "LiberationSerif-Regular.ttf"]
    elif kind == "serif_b":
        names = ["DejaVuSerif-Bold.ttf", "LiberationSerif-Bold.ttf"]
    elif kind == "sans_b":
        names = ["DejaVuSans-Bold.ttf", "LiberationSans-Bold.ttf"]
    else:
        names = ["DejaVuSans.ttf", "LiberationSans-Regular.ttf"]
    path = _find_font(names)
    if path:
        try:
            return ImageFont.truetype(path, size)
        except Exception:
            pass
    try:
        return ImageFont.load_default(size=size)
    except TypeError:
        return ImageFont.load_default()


# ---------------------------------------------------------------- text tools
def wrap(d, text, fnt, width):
    words = text.split()
    lines, cur = [], ""
    for w in words:
        trial = (cur + " " + w).strip()
        if d.textlength(trial, font=fnt) <= width or not cur:
            cur = trial
        else:
            lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines


def fit_font(d, kind, text, width, start, minimum=8):
    size = start
    while size > minimum:
        f = font(kind, size)
        if d.textlength(text, font=f) <= width:
            return f
        size -= 1
    return font(kind, minimum)


def para_lines(d, x, y, width, text, fnt, fill, leading=1.28, max_lines=None):
    lines = wrap(d, text, fnt, width)
    if max_lines is not None:
        lines = lines[:max_lines]
    lh = int(fnt.size * leading) if hasattr(fnt, "size") else 20
    for ln in lines:
        d.text((x, y), ln, font=fnt, fill=fill)
        y += lh
    return y


def badge(d, x, y, text, fill, size=11, fg=(255, 255, 255)):
    f = font("sans_b", size)
    tw = d.textlength(text, font=f)
    pad_x, pad_y = 6, 3
    d.rectangle((x, y, x + tw + pad_x * 2, y + f.size + pad_y * 2), fill=fill)
    d.text((x + pad_x, y + pad_y), text, font=f, fill=fg)
    return x + tw + pad_x * 2


def badge_w(d, text, size=11):
    f = font("sans_b", size)
    return d.textlength(text, font=f) + 12


def hline(d, x0, x1, y, fill=INK, width=2):
    d.rectangle((x0, y, x1, y + width - 1), fill=fill)


STATUS_FILL = {"CONFIRMED": GREEN, "OFFICIAL": BLUE, "REPORTED": BROWN,
               "CLAIM": CLAIMC}


def status_badge(d, x_right, y, status, size=10):
    w = badge_w(d, status, size)
    badge(d, x_right - w, y, status, STATUS_FILL[status], size)
    return w


# ---------------------------------------------------------------- canvas
img = Image.new("RGB", (W, H), CREAM)
d = ImageDraw.Draw(img)
d.rectangle((M - 2, 6, W - M + 2, H - 6), outline=INK, width=1)


def _fx(x, w, f):
    return x + w * f


def _fy(y, h, f):
    return y + h * f


_cur_tile = None


def vgrad(drw, box, top, bottom):
    """Vertical gradient sky inside box (x0, y0, x1, y1)."""
    x0, y0, x1, y1 = (int(v) for v in box)
    hh = max(y1 - y0, 1)
    for i in range(hh):
        t = i / max(hh - 1, 1)
        col = tuple(int(top[c] + (bottom[c] - top[c]) * t) for c in range(3))
        drw.line([(x0, y0 + i), (x1, y0 + i)], fill=col)


def soft_blobs(shapes, blur=4):
    """Blurred translucent blobs on the current tile (shadows, smoke)."""
    global _cur_tile
    if _cur_tile is None:
        return
    layer = Image.new("RGBA", _cur_tile.size, (0, 0, 0, 0))
    ld = ImageDraw.Draw(layer)
    for kind, box, fill, alpha in shapes:
        if kind == "ellipse":
            ld.ellipse(box, fill=fill + (alpha,))
        else:
            ld.rectangle(box, fill=fill + (alpha,))
    layer = layer.filter(ImageFilter.GaussianBlur(blur))
    rgba = _cur_tile.convert("RGBA")
    rgba.alpha_composite(layer)
    _cur_tile.paste(rgba.convert("RGB"), (0, 0))


def flame(drw, cx, base_y, w, h):
    """3-layer flame: outer glow, pointed mid tongue, pale core."""
    drw.ellipse((cx - w * 0.55, base_y - h * 0.25, cx + w * 0.55,
                 base_y + h * 0.15), fill=(230, 90, 20))
    drw.polygon([(cx - w * 0.32, base_y + h * 0.05),
                 (cx - w * 0.28, base_y - h * 0.45),
                 (cx - w * 0.08, base_y - h * 0.75),
                 (cx + w * 0.02, base_y - h * 0.95),
                 (cx + w * 0.18, base_y - h * 0.60),
                 (cx + w * 0.32, base_y - h * 0.25),
                 (cx + w * 0.30, base_y + h * 0.05)], fill=(245, 160, 30))
    drw.polygon([(cx - w * 0.16, base_y + h * 0.05),
                 (cx - w * 0.14, base_y - h * 0.30),
                 (cx, base_y - h * 0.55),
                 (cx + w * 0.14, base_y - h * 0.25),
                 (cx + w * 0.15, base_y + h * 0.05)], fill=(250, 220, 90))


def smoke_pair(drw, cx, top_y, w, h):
    """2-tone smoke column (blurred by caller via soft_blobs)."""
    drw.ellipse((cx - w * 0.28, top_y, cx + w * 0.28, top_y + h * 0.55),
                fill=(105, 105, 108))
    drw.ellipse((cx - w * 0.18, top_y + h * 0.25, cx + w * 0.38,
                 top_y + h * 0.80), fill=(150, 150, 152))


def ripples(drw, x, y, w, rows=3, gap=8):
    for i in range(rows):
        yy = y + i * gap
        for xx in range(int(x), int(x + w - 14), 26):
            drw.line([(xx, yy), (xx + 14, yy)], fill=(255, 255, 255), width=1)

# ---------------------------------------------------------------- illustrations
# Every scene: gradient sky + far layer + shaded main subject +
# foreground detail, one light source, a ground plane. All drawn fresh.

def art_kyiv(x, y, w, h):
    # dusk gradient, low sun, dark skyline, half-mast flags, candles
    vgrad(d, (x, y, x + w, y + h), (48, 62, 104), (238, 172, 118))
    d.ellipse((_fx(x, w, 0.12), _fy(y, h, 0.06), _fx(x, w, 0.26),
               _fy(y, h, 0.28)), fill=(250, 214, 130))
    for fx0, fw, fh in ((0.02, 0.11, 0.40), (0.15, 0.08, 0.52),
                        (0.25, 0.12, 0.36), (0.39, 0.09, 0.48),
                        (0.50, 0.11, 0.38), (0.63, 0.08, 0.56),
                        (0.73, 0.10, 0.42), (0.85, 0.12, 0.50)):
        d.rectangle((_fx(x, w, fx0), _fy(y, h, 0.76 - fh),
                     _fx(x, w, fx0 + fw), _fy(y, h, 0.76)),
                    fill=(56, 56, 76))
    d.rectangle((x, y + h * 0.76, x + w, y + h), fill=(76, 64, 60))
    for fx in (0.06, 0.94):
        px = _fx(x, w, fx)
        d.rectangle((px, _fy(y, h, 0.38), px + 2, _fy(y, h, 0.76)), fill=INK)
        d.polygon([(px + 2, _fy(y, h, 0.40)), (px + w * 0.08, _fy(y, h, 0.43)),
                   (px + 2, _fy(y, h, 0.46))], fill=(200, 40, 40))
    for fx, cw in ((0.24, 0.09), (0.46, 0.11), (0.68, 0.09)):
        cx = _fx(x, w, fx)
        by = _fy(y, h, 0.95)
        soft_blobs([("ellipse", (cx - w * cw * 0.9, by - h * 0.45,
                                 cx + w * cw * 0.9, by + h * 0.08),
                     (250, 200, 90), 70)], blur=5)
        d.rectangle((cx - w * cw * 0.28, by - h * 0.16, cx + w * cw * 0.28, by),
                    fill=(245, 240, 225), outline=(150, 140, 120), width=1)
        flame(d, cx, by - h * 0.16, w * cw * 0.7, h * 0.16)


def art_hormuz(x, y, w, h):
    # pale sky, sea band, distant tanker, main tanker burning, ripples
    vgrad(d, (x, y, x + w, y + h), (200, 216, 232), (240, 230, 206))
    vgrad(d, (x, _fy(y, h, 0.58), x + w, y + h), (122, 152, 180),
          (72, 102, 132))
    d.rectangle((_fx(x, w, 0.68), _fy(y, h, 0.48), _fx(x, w, 0.96),
                 _fy(y, h, 0.58)), fill=(118, 128, 138))
    d.rectangle((_fx(x, w, 0.74), _fy(y, h, 0.42), _fx(x, w, 0.80),
                 _fy(y, h, 0.48)), fill=(118, 128, 138))
    d.polygon([(_fx(x, w, 0.04), _fy(y, h, 0.60)),
               (_fx(x, w, 0.60), _fy(y, h, 0.60)),
               (_fx(x, w, 0.56), _fy(y, h, 0.76)),
               (_fx(x, w, 0.08), _fy(y, h, 0.76))], fill=(140, 40, 30))
    d.polygon([(_fx(x, w, 0.56), _fy(y, h, 0.60)),
               (_fx(x, w, 0.60), _fy(y, h, 0.60)),
               (_fx(x, w, 0.56), _fy(y, h, 0.76))], fill=(100, 28, 22))
    for i, col in enumerate(((40, 110, 150), (230, 120, 40), (200, 200, 200),
                            (230, 120, 40))):
        cx0 = _fx(x, w, 0.10 + i * 0.10)
        d.rectangle((cx0, _fy(y, h, 0.44), cx0 + w * 0.085, _fy(y, h, 0.60)),
                    fill=col, outline=INK, width=1)
    d.rectangle((_fx(x, w, 0.52), _fy(y, h, 0.42), _fx(x, w, 0.58),
                 _fy(y, h, 0.60)), fill=(250, 250, 248), outline=INK, width=1)
    sx = _fx(x, w, 0.30)
    smoke_pair(d, sx, _fy(y, h, 0.08), w * 0.20, h * 0.30)
    soft_blobs([("ellipse", (sx - w * 0.11, _fy(y, h, 0.08),
                             sx + w * 0.13, _fy(y, h, 0.34)),
                 (105, 105, 108), 70)], blur=4)
    flame(d, _fx(x, w, 0.24), _fy(y, h, 0.60), w * 0.11, h * 0.36)
    ripples(d, x + w * 0.06, _fy(y, h, 0.82), w * 0.88, rows=3, gap=9)


def art_sverdlov(x, y, w, h):
    # grey sky, far factory blocks, plant with shaded side, blast, drone
    vgrad(d, (x, y, x + w, y + h), (210, 220, 230), (240, 232, 212))
    d.rectangle((x, y + h * 0.72, x + w, y + h), fill=(198, 188, 164))
    for fx0, fw, fh in ((0.62, 0.09, 0.28), (0.73, 0.07, 0.36),
                        (0.82, 0.10, 0.24), (0.92, 0.06, 0.32)):
        d.rectangle((_fx(x, w, fx0), _fy(y, h, 0.72 - fh),
                     _fx(x, w, fx0 + fw), _fy(y, h, 0.72)),
                    fill=(150, 150, 148))
    d.rectangle((_fx(x, w, 0.05), _fy(y, h, 0.42), _fx(x, w, 0.55),
                 _fy(y, h, 0.72)), fill=(250, 250, 248), outline=INK, width=1)
    d.rectangle((_fx(x, w, 0.38), _fy(y, h, 0.42), _fx(x, w, 0.55),
                 _fy(y, h, 0.72)), fill=(214, 210, 200))
    for i in range(4):
        wx = _fx(x, w, 0.09 + i * 0.11)
        d.rectangle((wx, _fy(y, h, 0.50), wx + w * 0.07, _fy(y, h, 0.62)),
                    fill=(90, 130, 180))
    for fx in (0.60, 0.68):
        d.rectangle((_fx(x, w, fx), _fy(y, h, 0.24), _fx(x, w, fx + 0.045),
                     _fy(y, h, 0.72)), fill=(170, 60, 40))
    bx = _fx(x, w, 0.30)
    smoke_pair(d, bx, _fy(y, h, 0.00), w * 0.22, h * 0.26)
    soft_blobs([("ellipse", (bx - w * 0.12, _fy(y, h, 0.00),
                             bx + w * 0.14, _fy(y, h, 0.24)),
                 (105, 105, 108), 70)], blur=4)
    flame(d, bx, _fy(y, h, 0.42), w * 0.12, h * 0.34)
    dx, dy = _fx(x, w, 0.88), _fy(y, h, 0.12)
    d.polygon([(dx, dy - 6), (dx - 9, dy + 5), (dx + 9, dy + 5)], fill=INK)
    for t in range(1, 8):
        fx = t / 8
        px = dx + (_fx(x, w, 0.36) - dx) * fx
        py = dy + (_fy(y, h, 0.36) - dy) * fx
        if t % 2 == 1:
            d.line((px - 4, py, px + 4, py + 2), fill=INK, width=2)


def art_gaza(x, y, w, h):
    # cream sky, ground band, big tent + small tent, three flags
    vgrad(d, (x, y, x + w, y + h), (242, 234, 210), (228, 216, 182))
    d.rectangle((x, y + h * 0.70, x + w, y + h), fill=(198, 180, 142))
    soft_blobs([("ellipse", (_fx(x, w, 0.28), _fy(y, h, 0.66),
                             _fx(x, w, 0.72), _fy(y, h, 0.74)),
                 (0, 0, 0), 80)], blur=4)
    tx2 = _fx(x, w, 0.04)
    d.polygon([(tx2, _fy(y, h, 0.70)), (tx2 + w * 0.13, _fy(y, h, 0.48)),
               (tx2 + w * 0.26, _fy(y, h, 0.70))],
              fill=(214, 200, 170), outline=INK, width=1)
    tx = _fx(x, w, 0.28)
    d.polygon([(tx, _fy(y, h, 0.70)), (tx + w * 0.21, _fy(y, h, 0.32)),
               (tx + w * 0.42, _fy(y, h, 0.70))],
              fill=(240, 236, 220), outline=INK, width=1)
    d.polygon([(tx + w * 0.21, _fy(y, h, 0.32)), (tx + w * 0.42,
               _fy(y, h, 0.70)), (tx + w * 0.30, _fy(y, h, 0.70))],
              fill=(214, 200, 170))
    d.line((tx + w * 0.21, _fy(y, h, 0.32), tx + w * 0.21, _fy(y, h, 0.70)),
           fill=INK, width=1)
    for fx, col in ((0.74, (40, 90, 180)), (0.84, (220, 60, 50)),
                    (0.94, (40, 130, 70))):
        px = _fx(x, w, fx)
        d.rectangle((px, _fy(y, h, 0.26), px + 2, _fy(y, h, 0.70)), fill=INK)
        d.polygon([(px + 2, _fy(y, h, 0.26)), (px + w * 0.075, _fy(y, h, 0.31)),
                   (px + 2, _fy(y, h, 0.36))], fill=col)


def art_gonzalez(x, y, w, h):
    # dawn sky, low sun, control tower, runway, plane nose-right, flag
    vgrad(d, (x, y, x + w, y + h), (244, 192, 162), (250, 238, 212))
    d.ellipse((_fx(x, w, 0.82), _fy(y, h, 0.06), _fx(x, w, 0.95),
               _fy(y, h, 0.26)), fill=(250, 214, 130))
    d.rectangle((_fx(x, w, 0.08), _fy(y, h, 0.40), _fx(x, w, 0.12),
                 _fy(y, h, 0.72)), fill=(150, 140, 130))
    d.rectangle((_fx(x, w, 0.06), _fy(y, h, 0.36), _fx(x, w, 0.14),
                 _fy(y, h, 0.42)), fill=(120, 110, 100))
    d.rectangle((x, y + h * 0.72, x + w, y + h), fill=(178, 168, 148))
    soft_blobs([("ellipse", (_fx(x, w, 0.24), _fy(y, h, 0.74),
                             _fx(x, w, 0.88), _fy(y, h, 0.82)),
                 (0, 0, 0), 70)], blur=4)
    px0, py0 = _fx(x, w, 0.22), _fy(y, h, 0.44)
    d.polygon([(px0 + w * 0.06, py0 + h * 0.02), (px0 + w * 0.14, py0 - h * 0.18),
               (px0 + w * 0.19, py0 - h * 0.18), (px0 + w * 0.14, py0 + h * 0.06)],
              fill=(40, 90, 180))
    d.polygon([(px0 + w * 0.34, py0 + h * 0.10), (px0 + w * 0.48, py0 + h * 0.28),
               (px0 + w * 0.56, py0 + h * 0.28), (px0 + w * 0.46, py0 + h * 0.10)],
              fill=(200, 210, 220), outline=INK, width=1)
    d.ellipse((px0, py0, px0 + w * 0.62, py0 + h * 0.18), fill=(250, 250, 248),
              outline=INK, width=1)
    for i in range(6):
        wx = px0 + w * (0.06 + i * 0.075)
        d.ellipse((wx, py0 + h * 0.06, wx + w * 0.03, py0 + h * 0.12),
                  fill=(90, 130, 180))
    d.rectangle((px0 + w * 0.14, py0 + h * 0.20, px0 + w * 0.16, py0 + h * 0.28),
                fill=INK)
    d.rectangle((px0 + w * 0.50, py0 + h * 0.20, px0 + w * 0.52, py0 + h * 0.28),
                fill=INK)
    d.line((x, _fy(y, h, 0.80), x + w, _fy(y, h, 0.80)), fill=(255, 255, 255),
           width=2)
    fx = _fx(x, w, 0.90)
    d.rectangle((fx, _fy(y, h, 0.48), fx + 2, _fy(y, h, 0.72)), fill=INK)
    d.rectangle((fx + 2, _fy(y, h, 0.48), fx + w * 0.07, _fy(y, h, 0.53)),
                fill=(240, 200, 0))
    d.rectangle((fx + 2, _fy(y, h, 0.53), fx + w * 0.07, _fy(y, h, 0.58)),
                fill=(40, 90, 180))
    d.rectangle((fx + 2, _fy(y, h, 0.58), fx + w * 0.07, _fy(y, h, 0.63)),
                fill=(220, 60, 50))


def art_papua(x, y, w, h):
    # orange dusk, two-tone hills, town + smoke, walking figures
    vgrad(d, (x, y, x + w, y + h), (238, 150, 90), (250, 214, 150))
    d.ellipse((_fx(x, w, 0.74), _fy(y, h, 0.08), _fx(x, w, 0.88),
               _fy(y, h, 0.30)), fill=(250, 220, 120))
    d.polygon([(_fx(x, w, 0.0), _fy(y, h, 0.78)), (_fx(x, w, 0.30),
               _fy(y, h, 0.46)), (_fx(x, w, 0.62), _fy(y, h, 0.78))],
              fill=(150, 110, 70))
    d.polygon([(_fx(x, w, 0.45), _fy(y, h, 0.78)), (_fx(x, w, 0.75),
               _fy(y, h, 0.50)), (_fx(x, w, 1.0), _fy(y, h, 0.78))],
              fill=(120, 88, 55))
    for fx0, fw, fh in ((0.06, 0.08, 0.22), (0.16, 0.06, 0.30),
                        (0.24, 0.09, 0.18)):
        d.rectangle((_fx(x, w, fx0), _fy(y, h, 0.78 - fh),
                     _fx(x, w, fx0 + fw), _fy(y, h, 0.78)),
                    fill=(70, 55, 48))
    sx = _fx(x, w, 0.18)
    smoke_pair(d, sx, _fy(y, h, 0.26), w * 0.16, h * 0.24)
    soft_blobs([("ellipse", (sx - w * 0.08, _fy(y, h, 0.26),
                             sx + w * 0.10, _fy(y, h, 0.46)),
                 (105, 105, 108), 70)], blur=4)
    d.rectangle((x, y + h * 0.78, x + w, y + h), fill=(196, 158, 104))
    for i, fx in enumerate((0.48, 0.64, 0.80)):
        px = _fx(x, w, fx)
        py = _fy(y, h, 0.82)
        s = h * 0.16
        d.ellipse((px - s * 0.9, py + s * 0.22, px + s * 0.9, py + s * 0.30),
                  fill=(120, 88, 55))
        d.ellipse((px - s * 0.22, py - s * 1.15, px + s * 0.22, py - s * 0.72),
                  fill=INK)
        d.polygon([(px - s * 0.16, py - s * 0.72), (px + s * 0.16, py - s * 0.72),
                   (px + s * 0.10, py - s * 0.10), (px - s * 0.10, py - s * 0.10)],
                  fill=INK)
        d.line((px, py - s * 0.10, px - s * 0.22, py + s * 0.28), fill=INK,
               width=2)
        d.line((px, py - s * 0.10, px + s * 0.25, py + s * 0.26), fill=INK,
               width=2)
        if i == 1:
            d.rectangle((px - s * 0.28, py - s * 1.42, px + s * 0.28,
                         py - s * 1.18), fill=(90, 60, 30))


def art_woolworths(x, y, w, h):
    # dark navy, server racks far, warning screen, open padlock
    vgrad(d, (x, y, x + w, y + h), (24, 38, 72), (52, 72, 110))
    d.rectangle((x, y + h * 0.78, x + w, y + h), fill=(30, 40, 60))
    for i in range(4):
        rx = _fx(x, w, 0.06 + i * 0.23)
        d.rectangle((rx, _fy(y, h, 0.30), rx + w * 0.17, _fy(y, h, 0.78)),
                    fill=(70, 90, 120))
        for j in range(4):
            ry = _fy(y, h, 0.36 + j * 0.10)
            d.rectangle((rx + w * 0.02, ry, rx + w * 0.15, ry + 3),
                        fill=(140, 170, 200) if j % 2 else (90, 120, 150))
    sx0, sy0 = _fx(x, w, 0.55), _fy(y, h, 0.14)
    d.rectangle((sx0, sy0, sx0 + w * 0.38, sy0 + h * 0.56), fill=(250, 250, 248),
                outline=INK, width=1)
    d.polygon([(sx0 + w * 0.19, sy0 + h * 0.06), (sx0 + w * 0.08, sy0 + h * 0.30),
               (sx0 + w * 0.30, sy0 + h * 0.30)], fill=(214, 48, 32))
    d.rectangle((sx0 + w * 0.175, sy0 + h * 0.12, sx0 + w * 0.205, sy0 + h * 0.22),
                fill=(255, 255, 255))
    d.rectangle((sx0 + w * 0.175, sy0 + h * 0.25, sx0 + w * 0.205, sy0 + h * 0.28),
                fill=(255, 255, 255))
    for i in range(3):
        bx = sx0 + w * (0.06 + i * 0.11)
        d.rectangle((bx, sy0 + h * 0.44, bx + w * 0.07, sy0 + h * 0.50),
                    fill=(214, 48, 32))
    lx, ly = _fx(x, w, 0.08), _fy(y, h, 0.56)
    d.arc((lx, ly - h * 0.22, lx + w * 0.20, ly + h * 0.10), 180, 330,
          fill=YELLOW, width=5)
    d.rectangle((lx - w * 0.01, ly, lx + w * 0.21, ly + h * 0.26),
                fill=YELLOW, outline=INK, width=1)
    d.ellipse((lx + w * 0.075, ly + h * 0.08, lx + w * 0.135, ly + h * 0.16),
              fill=INK)
    d.rectangle((lx + w * 0.095, ly + h * 0.14, lx + w * 0.115, ly + h * 0.22),
                fill=INK)


def art_jobs(x, y, w, h):
    # pale sky, falling bars green -> red, dashed red trend, -6,000 tag
    vgrad(d, (x, y, x + w, y + h), (238, 234, 214), (226, 220, 196))
    base = _fy(y, h, 0.86)
    vals = (0.78, 0.70, 0.74, 0.58, 0.62, 0.46, 0.50, 0.34)
    c0, c1 = (28, 110, 60), (214, 48, 32)
    bw = w * 0.075
    for i, v in enumerate(vals):
        t = i / max(len(vals) - 1, 1)
        col = tuple(int(c0[c] + (c1[c] - c0[c]) * t) for c in range(3))
        bx = x + w * 0.06 + i * (bw + w * 0.03)
        bh = h * v
        d.rectangle((bx, base - bh, bx + bw, base), fill=col)
        d.rectangle((bx, base - bh, bx + bw, base - bh + 2),
                    fill=(255, 255, 255))
    d.line([(x, base), (x + w, base)], fill=INK, width=2)
    for t in range(0, 21):
        fx = t / 20
        px = x + w * 0.06 + (x + w * 0.92 - (x + w * 0.06)) * fx
        py = _fy(y, h, 0.16) + (_fy(y, h, 0.52) - _fy(y, h, 0.16)) * fx
        if t % 2 == 0:
            d.ellipse((px - 2, py - 2, px + 2, py + 2), fill=RED)
    f_a = font("sans_b", 12)
    d.rectangle((_fx(x, w, 0.60), _fy(y, h, 0.06), _fx(x, w, 0.94),
                 _fy(y, h, 0.24)), fill=RED)
    d.text((_fx(x, w, 0.63), _fy(y, h, 0.10)), "\u22126,000", font=f_a,
           fill=(255, 255, 255))

def art_aiselloff(x, y, w, h):
    # dark navy sky, chip with gold frame, big red arrow down
    vgrad(d, (x, y, x + w, y + h), (24, 38, 72), (58, 78, 120))
    d.rectangle((x, y + h * 0.76, x + w, y + h), fill=(30, 40, 60))
    base = _fy(y, h, 0.76)
    for i, v in enumerate((0.55, 0.48, 0.52, 0.40, 0.30, 0.18)):
        bx = x + w * (0.05 + i * 0.075)
        d.rectangle((bx, base - h * v * 0.5, bx + w * 0.05, base),
                    fill=(120, 140, 170))
    chx, chy = _fx(x, w, 0.08), _fy(y, h, 0.14)
    cw, chh = w * 0.42, h * 0.52
    d.rectangle((chx, chy, chx + cw, chy + chh), fill=INK)
    d.rectangle((chx + cw * 0.12, chy + chh * 0.12, chx + cw * 0.88,
                 chy + chh * 0.88), fill=(40, 40, 40), outline=YELLOW, width=2)
    d.rectangle((chx + cw * 0.32, chy + chh * 0.32, chx + cw * 0.68,
                 chy + chh * 0.68), fill=GREEN)
    f_ai = font("sans_b", max(10, int(h * 0.20)))
    d.text((chx + cw * 0.38, chy + chh * 0.36), "AI", font=f_ai,
           fill=(255, 255, 255))
    for i in range(3):
        off = cw * (0.22 + i * 0.28)
        d.rectangle((chx + off, chy - 5, chx + off + 5, chy), fill=INK)
        d.rectangle((chx + off, chy + chh, chx + off + 5, chy + chh + 5),
                    fill=INK)
    ax = _fx(x, w, 0.72)
    d.line((ax, _fy(y, h, 0.10), ax, _fy(y, h, 0.58)), fill=RED, width=6)
    d.polygon([(ax - w * 0.09, _fy(y, h, 0.52)), (ax + w * 0.09, _fy(y, h, 0.52)),
               (ax, _fy(y, h, 0.72))], fill=RED)


def art_bitcoin(x, y, w, h):
    # dark sky, gold coin with shaded side, red down-trend, small bars
    vgrad(d, (x, y, x + w, y + h), (24, 30, 52), (60, 60, 90))
    base = _fy(y, h, 0.84)
    for i, v in enumerate((0.30, 0.42, 0.36, 0.50, 0.28, 0.16)):
        bx = x + w * (0.58 + i * 0.068)
        d.rectangle((bx, base - h * v * 0.45, bx + w * 0.045, base),
                    fill=(150, 120, 60))
    d.line([(x, base), (x + w, base)], fill=(200, 200, 200), width=1)
    cx, cy = _fx(x, w, 0.30), _fy(y, h, 0.44)
    cr = min(w, h) * 0.30
    d.ellipse((cx - cr, cy - cr, cx + cr, cy + cr), fill=GOLD,
              outline=(160, 110, 20), width=2)
    d.pieslice((cx - cr, cy - cr, cx + cr, cy + cr), -90, 90,
               fill=(200, 148, 30))
    f_b = font("sans_b", int(cr * 0.95))
    d.text((cx - cr * 0.42, cy - cr * 0.48), "B", font=f_b,
           fill=(255, 255, 255))
    d.line((cx - cr * 0.10, cy - cr * 0.48, cx - cr * 0.10, cy + cr * 0.48),
           fill=(255, 255, 255), width=2)
    d.line((cx + cr * 0.12, cy - cr * 0.48, cx + cr * 0.12, cy + cr * 0.48),
           fill=(255, 255, 255), width=2)
    pts = [(_fx(x, w, 0.52), _fy(y, h, 0.18)), (_fx(x, w, 0.68), _fy(y, h, 0.34)),
           (_fx(x, w, 0.82), _fy(y, h, 0.30)), (_fx(x, w, 0.96), _fy(y, h, 0.52))]
    d.line(pts, fill=RED, width=3)
    d.polygon([(pts[-1][0] - 8, pts[-1][1] - 2), (pts[-1][0] - 8, pts[-1][1] + 8),
               (pts[-1][0] + 2, pts[-1][1] + 2)], fill=RED)


def art_nsa(x, y, w, h):
    # deep blue field, circuit traces, shield with padlock
    vgrad(d, (x, y, x + w, y + h), (28, 58, 128), (48, 84, 160))
    for yy in (0.18, 0.30, 0.72, 0.84):
        d.line((x + w * 0.04, _fy(y, h, yy), x + w * 0.96, _fy(y, h, yy)),
               fill=(90, 130, 190), width=1)
        for xx in (0.12, 0.45, 0.78, 0.92):
            px = _fx(x, w, xx)
            d.ellipse((px - 2, _fy(y, h, yy) - 2, px + 2, _fy(y, h, yy) + 2),
                      fill=(140, 180, 220))
    d.rectangle((x, y + h * 0.78, x + w, y + h), fill=(20, 40, 80))
    sx, sy = _fx(x, w, 0.42), _fy(y, h, 0.56)
    sr = min(w, h) * 0.28
    d.polygon([(sx, sy - sr), (sx + sr * 0.8, sy - sr * 0.6),
               (sx + sr * 0.8, sy + sr * 0.2), (sx, sy + sr),
               (sx - sr * 0.8, sy + sr * 0.2), (sx - sr * 0.8, sy - sr * 0.6)],
              fill=(250, 250, 248), outline=INK, width=1)
    d.polygon([(sx, sy - sr), (sx + sr * 0.8, sy - sr * 0.6),
               (sx + sr * 0.8, sy + sr * 0.2), (sx, sy + sr)],
              fill=(220, 224, 230))
    lx, ly = sx - w * 0.055, sy - h * 0.10
    d.arc((lx, ly - h * 0.10, lx + w * 0.11, ly + h * 0.04), 180, 360,
          fill=NAVY, width=3)
    d.rectangle((lx - w * 0.01, ly, lx + w * 0.12, ly + h * 0.16),
                fill=NAVY, outline=INK, width=1)
    d.ellipse((lx + w * 0.035, ly + h * 0.05, lx + w * 0.075, ly + h * 0.10),
              fill=YELLOW)


def art_shiveluch(x, y, w, h):
    # blue sky, far pale ridge, near dark ridge, erupting cone, ash
    vgrad(d, (x, y, x + w, y + h), (150, 190, 225), (214, 228, 240))
    d.rectangle((x, y + h * 0.80, x + w, y + h), fill=(190, 176, 140))
    far = [(0.0, 0.80), (0.18, 0.52), (0.34, 0.70), (0.52, 0.46),
           (0.68, 0.68), (0.84, 0.54), (1.0, 0.80)]
    d.polygon([(_fx(x, w, fx), _fy(y, h, fy)) for fx, fy in far],
              fill=(150, 165, 185))
    cx = _fx(x, w, 0.50)
    d.polygon([(cx - w * 0.34, _fy(y, h, 0.80)), (cx, _fy(y, h, 0.30)),
               (cx + w * 0.34, _fy(y, h, 0.80))], fill=(110, 105, 100))
    d.polygon([(cx, _fy(y, h, 0.30)), (cx + w * 0.34, _fy(y, h, 0.80)),
               (cx + w * 0.10, _fy(y, h, 0.80))], fill=(88, 84, 80))
    d.polygon([(cx, _fy(y, h, 0.30)), (cx - w * 0.09, _fy(y, h, 0.44)),
               (cx - w * 0.03, _fy(y, h, 0.40)), (cx + w * 0.04, _fy(y, h, 0.46)),
               (cx + w * 0.09, _fy(y, h, 0.44))], fill=(255, 255, 255))
    flame(d, cx, _fy(y, h, 0.32), w * 0.12, h * 0.30)
    smoke_pair(d, cx, _fy(y, h, 0.00), w * 0.28, h * 0.26)
    soft_blobs([("ellipse", (cx - w * 0.15, _fy(y, h, 0.00),
                             cx + w * 0.17, _fy(y, h, 0.30)),
                 (105, 105, 108), 90)], blur=4)
    for fx, fy in ((0.12, 0.34), (0.24, 0.50), (0.82, 0.30), (0.90, 0.48),
                   (0.70, 0.60)):
        px, py = _fx(x, w, fx), _fy(y, h, fy)
        d.ellipse((px - 1.5, py - 1.5, px + 1.5, py + 1.5), fill=(90, 90, 92))


def art_kim(x, y, w, h):
    # dawn sky, far hills, green armoured train, two flags
    vgrad(d, (x, y, x + w, y + h), (244, 196, 150), (250, 236, 208))
    d.ellipse((_fx(x, w, 0.80), _fy(y, h, 0.06), _fx(x, w, 0.94),
               _fy(y, h, 0.26)), fill=(250, 214, 130))
    d.polygon([(_fx(x, w, 0.0), _fy(y, h, 0.72)), (_fx(x, w, 0.28),
               _fy(y, h, 0.48)), (_fx(x, w, 0.60), _fy(y, h, 0.72))],
              fill=(170, 140, 100))
    d.rectangle((x, y + h * 0.72, x + w, y + h), fill=(196, 186, 158))
    soft_blobs([("ellipse", (_fx(x, w, 0.10), _fy(y, h, 0.70),
                             _fx(x, w, 0.90), _fy(y, h, 0.76)),
                 (0, 0, 0), 70)], blur=4)
    d.rectangle((_fx(x, w, 0.06), _fy(y, h, 0.40), _fx(x, w, 0.94),
                 _fy(y, h, 0.68)), fill=(30, 90, 60), outline=INK, width=1)
    d.rectangle((_fx(x, w, 0.06), _fy(y, h, 0.40), _fx(x, w, 0.94),
                 _fy(y, h, 0.48)), fill=(20, 70, 45))
    for i in range(5):
        wx = _fx(x, w, 0.11 + i * 0.16)
        d.rectangle((wx, _fy(y, h, 0.52), wx + w * 0.09, _fy(y, h, 0.62)),
                    fill=(200, 220, 230))
    d.line((x, _fy(y, h, 0.72), x + w, _fy(y, h, 0.72)), fill=INK, width=2)
    for i in range(4):
        wx = _fx(x, w, 0.16 + i * 0.20)
        d.ellipse((wx - 4, _fy(y, h, 0.68), wx + 4, _fy(y, h, 0.78)), fill=INK)
    for fx, col, fy0 in ((0.08, (220, 40, 40), 0.10),
                         (0.86, (40, 90, 180), 0.42)):
        px = _fx(x, w, fx)
        d.rectangle((px, _fy(y, h, fy0), px + 2, _fy(y, h, fy0 + 0.26)),
                    fill=INK)
        d.polygon([(px + 2, _fy(y, h, fy0)),
                   (px + w * 0.09, _fy(y, h, fy0 + 0.05)),
                   (px + 2, _fy(y, h, fy0 + 0.10))], fill=col)


def art_italy(x, y, w, h):
    # grey-blue morning sky, station hall with clock, halted train, signal
    vgrad(d, (x, y, x + w, y + h), (190, 200, 214), (232, 226, 210))
    d.rectangle((x, y + h * 0.70, x + w, y + h), fill=(168, 160, 142))
    # station hall, lit front / shaded side
    d.rectangle((_fx(x, w, 0.06), _fy(y, h, 0.34), _fx(x, w, 0.52),
                 _fy(y, h, 0.70)), fill=(240, 232, 210), outline=INK, width=1)
    d.rectangle((_fx(x, w, 0.36), _fy(y, h, 0.34), _fx(x, w, 0.52),
                 _fy(y, h, 0.70)), fill=(210, 200, 178))
    d.polygon([(_fx(x, w, 0.04), _fy(y, h, 0.34)), (_fx(x, w, 0.29),
               _fy(y, h, 0.20)), (_fx(x, w, 0.54), _fy(y, h, 0.34))],
              fill=(120, 60, 50))
    cx = _fx(x, w, 0.29)
    cy = _fy(y, h, 0.27)
    cr = min(w, h) * 0.055
    d.ellipse((cx - cr, cy - cr, cx + cr, cy + cr), fill=(250, 250, 248),
              outline=INK, width=1)
    d.line((cx, cy, cx, cy - cr * 0.6), fill=INK, width=1)
    d.line((cx, cy, cx + cr * 0.5, cy + cr * 0.2), fill=INK, width=1)
    for i in range(3):
        ax = _fx(x, w, 0.11 + i * 0.12)
        d.polygon([(ax, _fy(y, h, 0.70)), (ax + w * 0.05, _fy(y, h, 0.50)),
                   (ax + w * 0.10, _fy(y, h, 0.70))], fill=(60, 80, 100))
    # halted train on the platform
    d.rectangle((_fx(x, w, 0.56), _fy(y, h, 0.46), _fx(x, w, 0.96),
                 _fy(y, h, 0.68)), fill=(200, 60, 50), outline=INK, width=1)
    d.rectangle((_fx(x, w, 0.56), _fy(y, h, 0.46), _fx(x, w, 0.96),
                 _fy(y, h, 0.52)), fill=(240, 240, 238))
    for i in range(4):
        wx = _fx(x, w, 0.60 + i * 0.09)
        d.rectangle((wx, _fy(y, h, 0.54), wx + w * 0.055, _fy(y, h, 0.62)),
                    fill=(200, 220, 230))
    d.line((x, _fy(y, h, 0.72), x + w, _fy(y, h, 0.72)), fill=INK, width=2)
    for i in range(3):
        wx = _fx(x, w, 0.64 + i * 0.12)
        d.ellipse((wx - 3, _fy(y, h, 0.68), wx + 3, _fy(y, h, 0.76)), fill=INK)
    # red signal lamp
    sx = _fx(x, w, 0.90)
    d.rectangle((sx, _fy(y, h, 0.14), sx + 3, _fy(y, h, 0.44)), fill=INK)
    d.ellipse((sx - 5, _fy(y, h, 0.08), sx + 8, _fy(y, h, 0.16)),
              fill=(214, 48, 32), outline=INK, width=1)


def art_duterte(x, y, w, h):
    # courtroom: warm wood wall, bench, scales of justice, gavel
    vgrad(d, (x, y, x + w, y + h), (238, 226, 200), (226, 210, 178))
    d.rectangle((x, y + h * 0.72, x + w, y + h), fill=(150, 110, 70))
    # judge bench (far layer)
    d.rectangle((_fx(x, w, 0.08), _fy(y, h, 0.30), _fx(x, w, 0.92),
                 _fy(y, h, 0.72)), fill=(120, 82, 50), outline=INK, width=1)
    d.rectangle((_fx(x, w, 0.08), _fy(y, h, 0.30), _fx(x, w, 0.92),
                 _fy(y, h, 0.36)), fill=(90, 60, 36))
    # scales of justice, centred
    cx, cy = _fx(x, w, 0.50), _fy(y, h, 0.52)
    d.rectangle((cx - w * 0.10, _fy(y, h, 0.68), cx + w * 0.10,
                 _fy(y, h, 0.70)), fill=GOLD, outline=INK, width=1)
    d.rectangle((cx - 2, _fy(y, h, 0.22), cx + 2, _fy(y, h, 0.68)), fill=GOLD)
    d.ellipse((cx - 4, _fy(y, h, 0.18), cx + 4, _fy(y, h, 0.24)), fill=GOLD)
    d.line((cx - w * 0.22, _fy(y, h, 0.28), cx + w * 0.22, _fy(y, h, 0.28)),
           fill=GOLD, width=3)
    for side in (-1, 1):
        px = cx + side * w * 0.22
        d.line((px, _fy(y, h, 0.28), px - w * 0.05, _fy(y, h, 0.44)),
               fill=INK, width=1)
        d.line((px, _fy(y, h, 0.28), px + w * 0.05, _fy(y, h, 0.44)),
               fill=INK, width=1)
        d.pieslice((px - w * 0.07, _fy(y, h, 0.44), px + w * 0.07,
                    _fy(y, h, 0.56)), 0, 180, fill=GOLD, outline=INK)
    # gavel on the bench, right side
    gx = _fx(x, w, 0.78)
    d.line((gx, _fy(y, h, 0.60), gx + w * 0.10, _fy(y, h, 0.54)), fill=INK,
           width=2)
    d.rectangle((gx + w * 0.08, _fy(y, h, 0.50), gx + w * 0.16,
                 _fy(y, h, 0.56)), fill=(90, 60, 36), outline=INK, width=1)


# ---------------------------------------------------------------- card data
# (number, label, badge, title, body, why-or-None, source, status, art)
SCENES = [
    (1, "UKRAINE \u00b7 WAR", "DAY OF MOURNING",
     "Kyiv mourns 13 killed in two days of strikes",
     "Flags at half-mast and entertainment cancelled Friday as the "
     "capital honours civilians killed on 2\u20133 Dec; prosecutors later "
     "count 14 dead, 88 hurt.",
     None,
     "Kyiv City Hall \u00b7 Wikinews", "OFFICIAL", art_kyiv),
    (2, "STRAIT OF HORMUZ \u00b7 WAR", "3 TANKERS",
     "Three tankers hit sea mines in the Strait of Hormuz",
     "Iran's IRGC says three tankers hit mines since Thursday night. "
     "No ship named; the claim is unverified. CENTCOM says lanes "
     "are clear after destroying a 2nd mine drone.",
     None,
     "Al Jazeera \u00b7 Gulf News", "CLAIM", art_hormuz),
    (3, "RUSSIA \u00b7 WAR", "EXPLOSIVES PLANT",
     "Ukraine hits Russia's biggest explosives maker",
     "Zelenskyy says the Sverdlov plant \u2014 sole maker of octogen and "
     "hexogen for Iskander, Kinzhal and Zircon missiles \u2014 was hit, "
     "along with the 53rd GRAU Arsenal.",
     None,
     "Reuters \u00b7 Zelenskyy", "CONFIRMED", art_sverdlov),
    (4, "GAZA \u00b7 DIPLOMACY", "500 TROOPS",
     "US to send 500 troops to Gaza",
     "About 500 troops will deploy to Israeli-held Gaza within 60 days; "
     "Israel has signed the forces deal.",
     None, "Al Jazeera \u00b7 Wikinews", "OFFICIAL", art_gaza),
    (5, "VENEZUELA \u00b7 POLITICS", "BACK AFTER 2 YEARS",
     "Gonz\u00e1lez returns to Venezuela from exile",
     "Edmundo Gonz\u00e1lez, 77, lands outside Caracas late Thursday "
     "local time \u2014 01:15 UTC Friday.",
     None, "AP \u00b7 NPR", "CONFIRMED", art_gonzalez),
    (6, "INDONESIA \u00b7 CONFLICT", "62 KILLED",
     "At least 62 killed in Papua riots, police say",
     "Police say at least 62 died in days of rioting in Papua; the toll "
     "was announced Friday.",
     None, "Reuters", "OFFICIAL", art_papua),
    (7, "AUSTRALIA \u00b7 CYBER", "14M HIT",
     "Woolworths breach hits up to 14 million",
     "Hackers reached a database with about 14 million records. Cards "
     "and passwords were not hit.",
     None, "BleepingComputer \u00b7 AAP", "OFFICIAL", art_woolworths),
    (8, "US \u00b7 ECONOMY", "\u22126,000 JOBS",
     "US economy sheds 6,000 jobs in November",
     "Employers cut about 6,000 jobs, far below forecasts, while "
     "unemployment eased to 4.0%.",
     None, "BLS \u00b7 Reuters", "OFFICIAL", art_jobs),
    (9, "MARKETS \u00b7 TECH", "\u22127.8% NVIDIA",
     "AI selloff: Nvidia slides 7.8% on 10-Q fears",
     "Nvidia was reported set to miss its 10-Q deadline; shares fell "
     "7.8% to $138.75.",
     None, "WSJ \u00b7 Semafor", "REPORTED", art_aiselloff),
    (10, "CRYPTO \u00b7 MARKETS", "$52,358",
     "Bitcoin suffers worst day in four years",
     "Bitcoin fell 2.5% to $52,358, stretching a 9% overnight slide to "
     "a two-year low.",
     None, "Reuters", "REPORTED", art_bitcoin),
    (11, "US \u00b7 TECH", "CRYPTO PAUSE",
     "NSA asks AI labs to pause crypto research",
     "The NSA asked OpenAI and Anthropic to pause crypto work, the NYT "
     "reports.",
     None, "NYT \u00b7 Techmeme", "REPORTED", art_nsa),
    (12, "RUSSIA \u00b7 DISASTER", "ASH 10 KM",
     "Kamchatka's Shiveluch erupts, ash 10 km high",
     "The volcano blew at 03:51 UTC, sending ash about 10 km skyward; "
     "the aviation code went to red.",
     None, "Tokyo VAAC", "OFFICIAL", art_shiveluch),
    (13, "N. KOREA \u00b7 DIPLOMACY", "BACK AT DAWN",
     "Kim returns home at dawn after China visit",
     "Kim Jong Un rode his private train home early Friday after his "
     "first state visit to China.",
     None, "Reuters \u00b7 KCNA", "CONFIRMED", art_kim),
    (14, "ITALY \u00b7 LABOUR", "24-HOUR STRIKE",
     "Italy's general strike halts trains and flights",
     "Grassroots unions stop rail and air transport for 24 hours over "
     "pay and living costs.",
     None, "ENAC \u00b7 Travel Market", "CONFIRMED", art_italy),
    (15, "PHILIPPINES \u00b7 COURT", "TAKES THE STAND",
     "Sara Duterte testifies at impeachment trial",
     "The Philippine vice-president testifies for the first time on "
     "day 49 of her Senate trial.",
     None, "Reuters \u00b7 UNTV", "CONFIRMED", art_duterte),
]


def num_circle(x, y, n, r=11):
    d.ellipse((x - r, y - r, x + r, y + r), fill=INK)
    f = font("sans_b", r + 4)
    t = str(n)
    tw = d.textlength(t, font=f)
    d.text((x - tw / 2, y - r + 2), t, font=f, fill=(255, 255, 255))


def card_footer(x, y, width, source, status, src_size=9, st_size=9):
    stw = badge_w(d, status, st_size)
    f_src = fit_font(d, "sans", source, width - stw - 8, src_size, minimum=7)
    d.text((x, y + 1), source, font=f_src, fill=SOFT)
    status_badge(d, x + width, y, status, st_size)


def render_art(art, w, h):
    """Draw one illustration onto its own tile so nothing can bleed out."""
    global d, _cur_tile
    tmp = Image.new("RGB", (w, h), CREAM)
    saved = d
    d = ImageDraw.Draw(tmp)
    _cur_tile = tmp
    try:
        art(0, 0, w, h)
    finally:
        d = saved
        _cur_tile = None
    return tmp


def big_card(x, y, w, h, scene):
    n, label, badge_txt, title, body, why, source, status, art = scene
    d.rectangle((x, y, x + w, y + h), outline=INK, width=1)
    ill_h = 62
    img.paste(render_art(art, w - 2, ill_h), (x + 1, y + 1))
    d.rectangle((x + 1, y + 1, x + w - 2, y + 1 + ill_h), outline=INK, width=1)
    num_circle(x + 16, y + 16, n, 11)
    bw = badge_w(d, badge_txt, 11)
    badge(d, x + w - 6 - bw, y + 8, badge_txt, RED, 11)
    ly = y + ill_h + 6
    f_lab = font("sans_b", 11)
    d.text((x + 8, ly), label, font=f_lab, fill=RED)
    f_t = font("serif_b", 17)
    ty = ly + 14
    for ln in wrap(d, title, f_t, w - 16)[:2]:
        d.text((x + 8, ty), ln, font=f_t, fill=INK)
        ty += 19
    f_b = font("sans", 10)
    by = ty + 2
    para_lines(d, x + 8, by, w - 16, body, f_b, INK, leading=1.22,
               max_lines=3)
    card_footer(x + 8, y + h - 14, w - 16, source, status, src_size=10,
                st_size=9)


def small_card(x, y, w, h, scene):
    n, label, badge_txt, title, body, why, source, status, art = scene
    d.rectangle((x, y, x + w, y + h), outline=INK, width=1)
    ill_h = 44
    img.paste(render_art(art, w - 2, ill_h), (x + 1, y + 1))
    d.rectangle((x + 1, y + 1, x + w - 2, y + 1 + ill_h), outline=INK, width=1)
    num_circle(x + 13, y + 13, n, 9)
    bw = badge_w(d, badge_txt, 9)
    badge(d, x + w - 5 - bw, y + 6, badge_txt, RED, 9)
    ly = y + ill_h + 5
    f_lab = font("sans_b", 10)
    d.text((x + 7, ly), label, font=f_lab, fill=RED)
    f_t = font("serif_b", 13)
    ty = ly + 13
    for ln in wrap(d, title, f_t, w - 14)[:2]:
        d.text((x + 7, ty), ln, font=f_t, fill=INK)
        ty += 16
    f_b = font("sans", 10)
    para_lines(d, x + 7, ty + 2, w - 14, body, f_b, INK, leading=1.15,
               max_lines=3)
    card_footer(x + 7, y + h - 13, w - 14, source, status, src_size=9,
                st_size=8)

# ---------------------------------------------------------------- masthead
d.rectangle((M, 8, W - M, 88), fill=NAVY)
f_kick = font("sans_b", 13)
d.text((M + 8, 14), "THE WORLD IN ONE DAY", font=f_kick, fill=YELLOW)
meta = ("43 SOURCED STORIES  \u00b7  15 DRAWN SCENES  \u00b7  28 IN BRIEF"
        "  \u00b7  ALL TIMES UTC")
f_meta = fit_font(d, "sans_b", meta, 560, 12)
tw = d.textlength(meta, font=f_meta)
d.text((W - M - 8 - tw, 15), meta, font=f_meta, fill=(255, 255, 255))
f_title = fit_font(d, "serif_b", "Friday 4 December 2026", W - 2 * M - 16, 42)
tw = d.textlength("Friday 4 December 2026", font=f_title)
d.text(((W - tw) / 2, 26), "Friday 4 December 2026", font=f_title,
       fill=(255, 255, 255))
sub = ("Kyiv mourns 13  \u00b7  Hormuz tankers hit mines  \u00b7  Kim returns "
       "at dawn  \u00b7  US jobs fall 6,000")
f_sub = fit_font(d, "sans", sub, W - 2 * M - 16, 13)
tw = d.textlength(sub, font=f_sub)
d.text(((W - tw) / 2, 74), sub, font=f_sub, fill=(230, 230, 225))
d.rectangle((M, 90, W - M, 92), fill=RED)

# ---------------------------------------------------------------- numbers strip
NY = 95
f_num_lab = font("sans_b", 12)
d.text((M + 2, NY + 1), "FRIDAY", font=f_num_lab, fill=RED)
d.text((M + 2, NY + 16), "IN NUMBERS", font=f_num_lab, fill=RED)
NUMBERS = [
    ("62", "Papua toll reported Fri"),
    ("13", "mourned in Kyiv"),
    ("\u22126,000", "US jobs, November"),
    ("\u22127.8%", "Nvidia slides"),
    ("14M", "hit in Woolworths breach"),
    ("$52,358", "Bitcoin's low"),
]
NX0, NX1 = M + 96, W - M
CW = (NX1 - NX0) // 6
for i, (num, cap) in enumerate(NUMBERS):
    cx = NX0 + i * CW
    if i:
        d.line((cx - 6, NY + 2, cx - 6, NY + 44), fill=(200, 190, 170), width=1)
    f_num = fit_font(d, "serif_b", num, CW - 26, 25)
    d.text((cx, NY), num, font=f_num, fill=INK)
    f_cap = font("sans", 10)
    para_lines(d, cx, NY + 26, CW - 8, cap, f_cap, SOFT, leading=1.15,
               max_lines=2)
hline(d, M, W - M, 143, INK, 1)

# ---------------------------------------------------------------- timeline strip (UTC)
TY = 146
d.rectangle((M, TY, W - M, TY + 20), fill=TEAL)
f_tl_lab = font("sans_b", 11)
d.text((M + 8, TY + 4), "TIMELINE UTC", font=f_tl_lab, fill=YELLOW)
TIMELINE = [
    "01:15 Gonz\u00e1lez lands Caracas",
    "03:23 Alaska quake M5.4",
    "03:51 Shiveluch erupts",
    "05:43 KOSPI sell-side halt",
    "13:30 US payrolls \u22126,000",
    "15:00 Michigan sentiment 55.7",
    "21:00 Nasdaq closes \u22122.4%",
]
f_tl = fit_font(d, "sans_b", " \u00b7 ".join(TIMELINE), W - 2 * M - 120, 11)
tx = M + 8 + d.textlength("TIMELINE UTC  ", font=f_tl_lab)
for j, item in enumerate(TIMELINE):
    if j:
        d.text((tx, TY + 4), "\u00b7 ", font=f_tl, fill=(255, 255, 255))
        tx += d.textlength("\u00b7 ", font=f_tl)
    d.text((tx, TY + 4), item, font=f_tl, fill=(255, 255, 255))
    tx += d.textlength(item, font=f_tl)

# ---------------------------------------------------------------- card grid
BY, BH = 170, 186
BW = (W - 2 * M - 16) // 3
for i in range(3):
    big_card(M + i * (BW + 8), BY, BW, BH, SCENES[i])

SY, SH = 360, 144
SW = (W - 2 * M - 32) // 5
for row in range(2):
    for col in range(5):
        small_card(M + col * (SW + 8), SY + row * (SH + 4), SW, SH,
                   SCENES[3 + row * 5 + col])

# ---------------------------------------------------------------- bottom panels
PY, PH = 656, 232
MAP_W = 300
BRIEF_X = M + MAP_W + 8
BRIEF_W = W - M - BRIEF_X


def panel_header(x, y, w, left, right):
    d.rectangle((x, y, x + w, y + 24), fill=NAVY)
    f_l = fit_font(d, "sans_b", left, w * 0.62, 12)
    d.text((x + 8, y + 5), left, font=f_l, fill=(255, 255, 255))
    f_r = fit_font(d, "sans_b", right, w * 0.36, 11)
    tw = d.textlength(right, font=f_r)
    d.text((x + w - 8 - tw, y + 6), right, font=f_r, fill=YELLOW)


# ---- map panel (ocean gradient, no grid, organic coastlines)
d.rectangle((M, PY, M + MAP_W, PY + PH), outline=INK, width=1)
panel_header(M, PY, MAP_W, "WHERE IT HAPPENED", "PINS 1\u201315")
mx0, my0 = M + 1, PY + 25
mx1, my1 = M + MAP_W - 1, PY + PH - 26
vgrad(d, (mx0, my0, mx1, my1), (196, 214, 230), (168, 194, 216))
MAP_PW = mx1 - mx0
MAP_PH = MAP_PW * 150.0 / 360.0
MAP_Y0 = my0 + (my1 - my0 - MAP_PH) / 2.0


def ll(lon, lat):
    return (mx0 + (lon + 180.0) / 360.0 * MAP_PW,
            MAP_Y0 + (90.0 - lat) / 150.0 * MAP_PH)


CONTINENTS = [
    # North America
    [(-168, 66), (-158, 71), (-140, 70), (-125, 71), (-110, 73), (-95, 80),
     (-85, 69), (-76, 71), (-65, 60), (-55, 47), (-60, 44), (-70, 42),
     (-75, 35), (-80, 26), (-84, 30), (-90, 21), (-95, 16), (-97, 16),
     (-105, 20), (-112, 24), (-117, 32), (-125, 40), (-124, 49), (-135, 58),
     (-152, 58), (-162, 58), (-168, 66)],
    # Greenland
    [(-58, 64), (-48, 60), (-40, 66), (-45, 72), (-55, 76), (-62, 75),
     (-62, 70), (-58, 64)],
    # South America
    [(-80, 9), (-72, 8), (-62, 8), (-52, 5), (-44, 2), (-35, -6), (-35, -15),
     (-40, -23), (-48, -28), (-52, -33), (-58, -38), (-65, -45), (-70, -52),
     (-73, -50), (-73, -37), (-73, -25), (-77, -12), (-80, -4), (-80, 9)],
    # Eurasia (one loop, no internal seam)
    [(-10, 36), (-9, 43), (-2, 49), (2, 51), (8, 57), (12, 55), (18, 56),
     (21, 58), (24, 60), (28, 65), (32, 70), (40, 67), (48, 68), (58, 69),
     (68, 73), (78, 72), (90, 75), (105, 77), (120, 76), (135, 72),
     (150, 70), (158, 66), (168, 66), (170, 60), (162, 58), (158, 53),
     (150, 50), (142, 45), (138, 38), (132, 35), (129, 33), (126, 32),
     (122, 31), (120, 25), (116, 23), (110, 20), (108, 16), (105, 10),
     (103, 8), (100, 7), (98, 10), (95, 15), (92, 16), (90, 22), (88, 21),
     (86, 20), (83, 18), (80, 15), (77, 8), (76, 10), (74, 14), (72, 20),
     (70, 22), (67, 25), (64, 25), (61, 25), (58, 26), (56, 27), (53, 28),
     (51, 29), (49, 30), (48, 29), (47, 30), (44, 32), (42, 36), (39, 36),
     (36, 36), (33, 36), (30, 36), (32, 31), (30, 31), (25, 32), (20, 32),
     (15, 33), (11, 34), (10, 37), (5, 37), (0, 36), (-6, 35), (-10, 36)],
    # Africa
    [(-6, 35), (-10, 31), (-15, 27), (-17, 21), (-17, 15), (-15, 11),
     (-11, 8), (-8, 5), (-4, 5), (2, 6), (6, 4), (9, 4), (9, -1), (12, -5),
     (13, -10), (12, -17), (14, -22), (16, -28), (19, -34), (25, -34),
     (28, -32), (32, -28), (35, -22), (38, -18), (40, -12), (42, -5),
     (45, 0), (48, 5), (51, 10), (48, 11), (44, 12), (41, 14), (39, 18),
     (37, 22), (35, 28), (32, 31), (28, 32), (22, 33), (15, 33), (10, 37),
     (5, 37), (0, 36), (-6, 35)],
    # Australia
    [(113, -22), (114, -30), (115, -35), (120, -34), (124, -33), (129, -32),
     (132, -32), (136, -35), (138, -35), (140, -38), (145, -38), (147, -39),
     (150, -37), (153, -32), (153, -27), (151, -24), (149, -20), (146, -19),
     (143, -17), (142, -14), (142, -11), (137, -12), (135, -12), (132, -11),
     (130, -13), (126, -14), (124, -15), (122, -17), (120, -20), (117, -20),
     (114, -22), (113, -22)],
    # Japan
    [(130, 31), (132, 33), (134, 34), (136, 35), (138, 35), (140, 36),
     (140, 39), (141, 41), (142, 43), (144, 44), (143, 42), (141, 40),
     (139, 38), (137, 37), (135, 35), (133, 34), (131, 33), (130, 31)],
    # Indonesia (thin island chain)
    [(95, 5), (97, 5), (100, 0), (102, -2), (104, -4), (106, -6), (110, -7),
     (114, -8), (118, -9), (122, -9), (126, -9), (130, -8), (134, -8),
     (138, -8), (140, -8), (141, -6), (140, -3), (138, 0), (135, 0),
     (132, -1), (130, 0), (128, 1), (126, 1), (124, 1), (122, 1), (120, 1),
     (118, 0), (116, -1), (114, -2), (112, 0), (110, 2), (108, 4), (106, 5),
     (104, 5), (102, 4), (100, 3), (98, 4), (96, 5), (95, 5)],
    # New Zealand
    [(167, -45), (170, -43), (173, -41), (175, -38), (177, -38), (174, -41),
     (172, -43), (169, -46), (167, -45)],
    # United Kingdom
    [(-5, 50), (-3, 53), (-5, 56), (-3, 58), (-1, 57), (0, 53), (-1, 51),
     (-3, 50), (-5, 50)],
    # Madagascar
    [(44, -16), (47, -15), (50, -16), (49, -20), (47, -25), (45, -25),
     (44, -20), (44, -16)],
]
for poly in CONTINENTS:
    d.polygon([ll(lon, lat) for lon, lat in poly], fill=LAND)
ey = ll(0, 0)[1]
for gx in range(int(mx0), int(mx1), 8):
    d.line((gx, ey, gx + 4, ey), fill=(150, 170, 190), width=1)
PINS = {
    1: (30.5, 50.5), 2: (56.5, 26.5), 3: (43.4, 56.2), 4: (34.5, 31.5),
    5: (-66.9, 10.5), 6: (138.0, -4.0), 7: (151.2, -33.9), 8: (-77.0, 38.9),
    9: (127.0, 37.5), 10: (-74.0, 40.7), 11: (-76.7, 39.1),
    12: (162.6, 56.6), 13: (116.4, 39.9), 14: (12.5, 41.9), 15: (121.0, 14.6),
}
PIN_SHIFT = {1: (-10, -8), 3: (18, -12), 9: (10, -8), 11: (-14, 12),
             13: (-12, -8), 8: (0, -10), 10: (12, 8), 14: (-16, 14)}
for n, (lon, lat) in PINS.items():
    tx, ty = ll(lon, lat)
    dx, dy = PIN_SHIFT.get(n, (0, 0))
    cx, cy = tx + dx, ty + dy
    if (dx, dy) != (0, 0):
        d.line((cx, cy, tx, ty), fill=(120, 60, 60), width=1)
        d.ellipse((tx - 2, ty - 2, tx + 2, ty + 2), fill=(120, 60, 60))
    d.ellipse((cx - 6, cy - 6, cx + 6, cy + 6), fill=RED,
              outline=(255, 255, 255), width=1)
    f_p = font("sans_b", 8)
    t = str(n)
    tw = d.textlength(t, font=f_p)
    d.text((cx - tw / 2, cy - 5), t, font=f_p, fill=(255, 255, 255))
f_cap = font("sans", 9)
para_lines(d, M + 8, PY + PH - 24, MAP_W - 16,
           "Pins match scenes 1\u201315. Pin 10 marks New York markets; "
           "pin 9 is Seoul; pin 13 is Beijing.", f_cap, SOFT, leading=1.2,
           max_lines=2)

# ---- brief panel
d.rectangle((BRIEF_X, PY, BRIEF_X + BRIEF_W, PY + PH), outline=INK, width=1)
panel_header(BRIEF_X, PY, BRIEF_W, "ALSO ON FRIDAY 4 DECEMBER",
             "28 MORE STORIES \u00b7 ALL SOURCED")
BRIEFS = [
    ("ODESA", "Russia hits civilian sites in 3 regions; 5 hurt", "KURS"),
    ("RBI", "Repo rate up 50 bps to 6.00%; Sensex +430", "BUSINESSLINE"),
    ("OECD", "2026 global growth forecast raised to 3.2%", "GULF NEWS"),
    ("OIL", "Brent \u22120.9% to $92.10; WTI $82.32", "AL JAZEERA"),
    ("S. KOREA", "Yoon's drone-case term cut to 23 years", "REUTERS"),
    ("INDIA", "Top court rejects Adani Dharavi challenge", "REUTERS"),
    ("RUPIAH", "Bank Indonesia steadies rupiah after record low", "REUTERS"),
    ("US", "Trump pardons boxing legend Joe Louis", "TRUTH SOCIAL"),
    ("AI", "Cognition raises $3bn+ at $78bn valuation", "WSJ"),
    ("AI HEALTH", "Google ships MedGemma 2, runs offline on phones",
     "THE DECODER"),
    ("HEALTH", "FDA approves once-daily oral Ozempic 25 mg", "FDA"),
    ("US HEALTH", "29.8m Americans uninsured in H1 2026", "REUTERS"),
    ("UK FLU", "Flu beds 3,834, highest this season", "NHS"),
    ("CHESS", "Gukesh\u2013Sindarov draw Game 8; Sindarov leads 5\u20133",
     "MYKHEL"),
    ("SWIMMING", "McIntosh beats Ledecky in 400m freestyle", "US OPEN"),
    ("HEATWAVE", "Sydney swelters; Birdsville hits 43\u00b0C", "ONE TURN"),
    ("FIRE", "Cape Town blaze destroys 100 shacks", "ONE TURN"),
    ("OBITUARY", "Actor Chi McBride dies aged 65", "THE BULL SHEET"),
    ("CRICKET", "IPL 2027 auction: 282 players, no Bangladeshis", "MYKHEL"),
    ("CUBA", "Canadian pilot drops leaflets over Havana", "USA TODAY"),
    ("AUSTRIA", "Military service extended to 9 months", "REUTERS"),
    ("KOSPI", "Seoul index falls 5.01%; sell-side halt at 14:43", "JOONGANG"),
    ("SENTIMENT", "US consumer mood rises to 55.7, 10-month high", "REUTERS"),
    ("TORNADOES", "\u22653 tornadoes hit Alabama and Mississippi",
     "WEATHER.COM"),
    ("N. KOREA", "First nuclear sub nearly built, Seoul says", "REUTERS"),
    ("QUAKE", "M5.4 quake 121 km south of Unalaska, Alaska", "USGS"),
    ("ESTONIA", "Tallinn: we would close the Baltic Sea", "DEFENCE24"),
    ("MONASH IVF", "Hackers steal sensitive patient data", "AAP"),
]
COLW = (BRIEF_W - 16 - 12) // 2
for idx, (topic, text, src) in enumerate(BRIEFS):
    col = idx // 14
    row = idx % 14
    bx = BRIEF_X + 8 + col * (COLW + 12)
    by = PY + 28 + row * 14
    if row:
        d.line((bx, by - 3, bx + COLW, by - 3), fill=(220, 210, 190), width=1)
    size = 9
    while size > 7:
        f_t = font("sans_b", size)
        f_x = font("sans", size)
        f_s = font("sans_b", size)
        total = (d.textlength(topic + " ", font=f_t)
                 + d.textlength(text, font=f_x)
                 + d.textlength("  " + src, font=f_s))
        if total <= COLW:
            break
        size -= 1
    f_t = font("sans_b", size)
    f_x = font("sans", size)
    f_s = font("sans_b", size)
    d.text((bx, by), topic + " ", font=f_t, fill=RED)
    tx = bx + d.textlength(topic + " ", font=f_t)
    d.text((tx, by), text, font=f_x, fill=INK)
    sw = d.textlength(src, font=f_s)
    d.text((bx + COLW - sw, by), src, font=f_s, fill=SOFT)

# ---------------------------------------------------------------- date-check strip
DY = PY + PH + 6
d.rectangle((M, DY, W - M, DY + 56), fill=NAVY)
lab = "DATE CHECK \u2014 NOT 4 DEC, SO LEFT OUT:"
f_lab = font("sans_b", 11)
d.text((M + 8, DY + 3), lab, font=f_lab, fill=YELLOW)
ex1 = ("3 Dec: Nepal declares 3,915 flood missing dead \u00b7 Trump signs "
       "permitting law \u00b7 Huang grilled in Senate \u00b7 India quota bill "
       "passes \u00b7 WMO El Ni\u00f1o call \u00b7 Trump-Warsh rate call")
ex2 = ("2 Dec: Gaia DR4 \u00b7 Spotify Wrapped \u00b7 Epstein Act clears "
       "Senate \u00b7 1 Dec: \u201cslopaganda\u201d is word of the year \u00b7 "
       "California levee breaks \u00b7 3 Dec 2025: UN Ukraine-children vote")
ex3 = ("GREY, LABELLED AS SUCH: Kyiv mourning marks 2\u20133 Dec strikes \u00b7 "
       "Papua toll covers days of rioting, announced Fri \u00b7 "
       "Gonz\u00e1lez landed 21:15 Caracas Thu = 01:15 UTC Fri")
f_ex = fit_font(d, "sans", ex1, W - 2 * M - 16, 10)
d.text((M + 8, DY + 16), ex1, font=f_ex, fill=(255, 255, 255))
f_ex2 = fit_font(d, "sans", ex2, W - 2 * M - 16, 10)
d.text((M + 8, DY + 28), ex2, font=f_ex2, fill=(255, 255, 255))
f_ex3 = fit_font(d, "sans", ex3, W - 2 * M - 16, 10)
d.text((M + 8, DY + 40), ex3, font=f_ex3, fill=(230, 220, 160))

# ---------------------------------------------------------------- footer
FY = DY + 62
foot_l = ("All 43 stories occurred or broke on Friday 4 December 2026 "
          "(UTC). Illustrations are drawn editorial artwork, not photos.")
foot_r = ("CONFIRMED 2+ outlets \u00b7 OFFICIAL agency/data \u00b7 REPORTED "
          "single outlet \u00b7 CLAIM unverified claim")
f_fl = fit_font(d, "sans", foot_l, 540, 10)
f_fr = fit_font(d, "sans_b", foot_r, 440, 9)
d.text((M + 2, FY), foot_l, font=f_fl, fill=SOFT)
tw = d.textlength(foot_r, font=f_fr)
d.text((W - M - 2 - tw, FY), foot_r, font=f_fr, fill=SOFT)

# ---------------------------------------------------------------- save
out = _out_dir()
os.makedirs(out, exist_ok=True)
path = os.path.join(out, "entry.png")
img.save(path, "PNG", optimize=False)
print("entry.png saved", img.size, os.path.getsize(path), "bytes")
