"""Lay out the 600x750 pixel-native poster and export it at 2x (1200x1500)."""
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent.parent
ASSETS = ROOT / 'assets'
FONTS = ASSETS / 'fonts'
S = 2                    # final export scale
W, H = 600, 750          # pixel-native canvas

C = {
    'bg': '#070A1B',
    'bg_grid': '#0B1026',
    'bg_dot': '#141C3B',
    'panel': '#060918',
    'panel_dot': '#0D1430',
    'line': '#2D3962',
    'line_soft': '#1A2344',
    'cream': '#F7F3E8',
    'white': '#F7F9FF',
    'muted': '#8E9BC0',
    'muted2': '#6B78A2',
    'cyan': '#5AD7FF',
    'cyan_dark': '#1D5875',
    'orange': '#FF8A4C',
    'orange_dark': '#9C4027',
    'mars': '#E36A38',
    'yellow': '#FFD166',
    'red': '#FF6B6B',
    'green': '#8BE28B',
    'dim': '#1D2542',
}

_font_cache = {}
def font(size, bold=False):
    key = (size, bold)
    if key not in _font_cache:
        name = 'Silkscreen-Bold.ttf' if bold else 'Silkscreen-Regular.ttf'
        _font_cache[key] = ImageFont.truetype(str(FONTS / name), size)
    return _font_cache[key]

def text_mask(txt, size, bold=False):
    f = font(size, bold)
    box = f.getbbox(txt)
    w, h = max(1, box[2] - box[0]), max(1, box[3] - box[1])
    im = Image.new('L', (w, h), 0)
    d = ImageDraw.Draw(im)
    d.text((-box[0], -box[1]), txt, font=f, fill=255)
    # Hard threshold: guarantees razor-sharp pixel lettering.
    return im.point(lambda p: 255 if p >= 96 else 0)

def draw_text(img, xy, txt, size, color, bold=False, anchor='lt', shadow=None, shadow_off=(2, 2)):
    """anchor: l/c/r + t (top ink aligned to xy[1])."""
    mask = text_mask(txt, size, bold)
    x, y = xy
    if anchor[0] == 'c':
        x -= mask.width // 2
    elif anchor[0] == 'r':
        x -= mask.width
    if shadow:
        sm = Image.new('RGB', mask.size, shadow)
        img.paste(sm, (x + shadow_off[0], y + shadow_off[1]), mask)
    img.paste(Image.new('RGB', mask.size, color), (x, y), mask)
    return mask.size

def px_rect(d, box, fill=None, outline=None, width=1):
    x0, y0, x1, y1 = box
    d.rectangle([x0, y0, x1 - 1, y1 - 1], fill=fill, outline=outline, width=width)

def draw_bars(img, d, x, y, label, value, n_filled, color):
    draw_text(img, (x, y), label, 8, C['muted'], False)
    bx = x + 62
    by = y
    for i in range(10):
        col = color if i < n_filled else C['dim']
        d.rectangle([bx + i*10, by, bx + i*10 + 7, by + 7], fill=col)
        if i < n_filled:
            hi = tuple(min(255, int(c*1.18) + 10) for c in tuple(bytes.fromhex(color.lstrip('#'))))
            d.point((bx + i*10 + 1, by + 1), fill='#%02X%02X%02X' % hi)
            d.point((bx + i*10 + 2, by + 1), fill='#%02X%02X%02X' % hi)
    draw_text(img, (x + 172, y), value, 8, C['cream'], True, anchor='rt')

def build():
    (ROOT / 'work').mkdir(exist_ok=True)
    img = Image.new('RGB', (W, H), C['bg'])
    d = ImageDraw.Draw(img)

    # --- Background texture: quiet dotted engineering grid -------------------
    for gx in range(12, W, 24):
        for gy in range(12, H, 24):
            d.point((gx, gy), fill=C['bg_dot'])
    for gx in range(24, W, 48):
        d.line([(gx, 0), (gx, H)], fill=C['bg_grid'])
    for gy in range(24, H, 48):
        d.line([(0, gy), (W, gy)], fill=C['bg_grid'])

    # --- Outer pixel frame ---------------------------------------------------
    px_rect(d, (6, 6, W-6, H-6), outline=C['line'], width=2)
    # corner chips
    for cx, cy, col in [(6, 6, C['cyan']), (W-14, 6, C['orange']), (6, H-14, C['orange']), (W-14, H-14, C['cyan'])]:
        d.rectangle([cx, cy, cx+7, cy+7], fill=col)

    # --- Masthead ------------------------------------------------------------
    draw_text(img, (24, 12), 'PIXEL ARCHIVE // 001', 8, C['muted'], False)
    draw_text(img, (W-24, 12), '80 x 90 PX  /  2026', 8, C['muted2'], False, anchor='rt')

    # Big chunky title with hard offset shadow.
    draw_text(img, (60, 30), 'ELON MUSK', 64, C['cream'], True, shadow=C['orange_dark'], shadow_off=(4, 4))
    # small pixel spark next to the title
    d.rectangle([556, 34, 563, 41], fill=C['cyan'])
    d.rectangle([564, 42, 571, 49], fill=C['orange'])
    d.rectangle([548, 42, 555, 49], fill=C['cyan'])

    draw_text(img, (60, 84), 'THE PIXEL EDITION', 16, C['cyan'], True)
    draw_text(img, (W-60, 84), 'FOUNDER MODE', 16, C['orange'], True, anchor='rt')
    d.line([(60, 104), (W-60, 104)], fill=C['line'])
    for mx in range(60, W-60+1, 12):
        d.point((mx, 104), fill=C['cyan'] if (mx // 12) % 4 == 0 else C['line'])

    # --- Hero panel ----------------------------------------------------------
    panel = (40, 118, W-40, 620)
    px_rect(d, panel, fill=C['panel'], outline=C['line'], width=2)
    px_rect(d, (43, 121, W-43, 617), outline=C['line_soft'], width=1)
    # dotted panel texture
    for gx in range(54, W-50, 16):
        for gy in range(132, 612, 16):
            d.point((gx, gy), fill=C['panel_dot'])
    # corner chips on the panel
    for cx, cy, col in [(40, 118, C['cyan']), (W-48, 118, C['orange']), (40, 612, C['orange']), (W-48, 612, C['cyan'])]:
        d.rectangle([cx, cy, cx+7, cy+7], fill=col)

    draw_text(img, (56, 130), '1UP', 8, C['cyan'], True)
    draw_text(img, (W-56, 130), 'HI 001337', 8, C['yellow'], True, anchor='rt')

    # sprite 80x90 -> 400x450, nearest neighbour, centered
    scene = Image.open(ASSETS / 'musk-scene-80x90.png').convert('RGB')
    scene_big = scene.resize((400, 450), Image.Resampling.NEAREST)
    img.paste(scene_big, (100, 148))
    # crisp double frame around the hero window
    px_rect(d, (97, 145, 503, 601), outline=C['line'], width=1)
    px_rect(d, (99, 147, 501, 599), outline='#000000', width=1)
    # tiny corner ticks
    for cx, cy in [(93, 141), (495, 141), (93, 589), (495, 589)]:
        d.line([(cx, cy+8), (cx, cy), (cx+8, cy)], fill=C['cyan'], width=2)

    # caption strip at bottom of panel
    draw_text(img, (56, 605), 'PORTRAIT CLASS: FOUNDER', 8, C['muted'], False)
    draw_text(img, (W-56, 605), 'MARS OR BUST', 8, C['orange'], True, anchor='rt')

    # --- Character sheet -----------------------------------------------------
    y0 = 636
    rows = [
        ('CLASS', 'FOUNDER'),
        ('GUILD', 'ENGINEERS'),
        ('WEAPON', 'FIRST PRINCIPLES'),
        ('ARMOR', 'OPTIMISM'),
    ]
    for i, (k, v) in enumerate(rows):
        yy = y0 + i*12
        draw_text(img, (48, yy), k, 8, C['muted'], False)
        draw_text(img, (112, yy), v, 8, C['cream'], True)

    # vertical divider
    d.line([(302, y0-2), (302, y0+45)], fill=C['line'])
    draw_bars(img, d, 320, y0,      'VISION', '99', 10, C['cyan'])
    draw_bars(img, d, 320, y0 + 12, 'RISK',   '98', 9,  C['orange'])
    draw_bars(img, d, 320, y0 + 24, 'SLEEP',  '01', 1,  C['red'])
    draw_bars(img, d, 320, y0 + 36, 'MARS',   '80', 8,  C['mars'])

    # --- Footer --------------------------------------------------------------
    d.line([(40, 698), (W-40, 698)], fill=C['line'])
    draw_text(img, (W//2, 704), 'PRESS START TO DISRUPT', 16, C['cream'], True, anchor='ct')
    draw_text(img, (W//2, 724), 'UNOFFICIAL FAN ART  /  NOT AFFILIATED WITH ELON MUSK', 8, C['muted2'], False, anchor='ct')

    # --- Export --------------------------------------------------------------
    img.save(ROOT / 'work' / 'poster-native-600x750.png')
    final = img.resize((W*S, H*S), Image.Resampling.NEAREST)
    final.save(ROOT / 'pixel-musk-poster.png', optimize=True)
    print('poster exported:', final.size)

if __name__ == '__main__':
    build()
