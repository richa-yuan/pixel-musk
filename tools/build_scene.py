"""Compose the 80x90 pixel scene and export reusable layers/metadata."""
from pathlib import Path
import json, random, math
import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
ASSETS = ROOT / 'assets'
W, H = 80, 90

def hx(s):
    s = s.lstrip('#')
    return np.array([int(s[i:i+2], 16) for i in (0, 2, 4)], dtype=np.float32)

BAYER = np.array([[0,8,2,10],[12,4,14,6],[3,11,1,9],[15,7,13,5]], dtype=np.float32) / 16.0 + 0.5/16.0

def dither_ramp(t, cols):
    """t float 0..1; cols list of hex. Ordered 4x4 Bayer dither."""
    cols = np.array([hx(c) for c in cols], dtype=np.float32)
    h, w = t.shape
    pos = np.clip(t, 0, 1) * (len(cols) - 1)
    idx = np.floor(pos).astype(int)
    frac = pos - idx
    b = np.tile(BAYER, (h // 4 + 1, w // 4 + 1))[:h, :w]
    idx = np.clip(idx + (frac > b), 0, len(cols) - 1)
    return cols[idx]

def make_background():
    yy, xx = np.indices((H, W))
    # Space gradient with subtle ordered dithering.
    stops = [(0, '#040713'), (24, '#0A1027'), (48, '#11152E'), (68, '#1B1838')]
    bg = np.zeros((H, W, 3), dtype=np.float32)
    for i in range(len(stops) - 1):
        y0, c0 = stops[i]; y1, c1 = stops[i + 1]
        sel = (yy >= y0) & (yy < (y1 if i < len(stops) - 2 else H))
        t = (yy - y0) / float(y1 - y0)
        ramp = dither_ramp(t, [c0, c1])
        bg[sel] = ramp[sel]

    # Little blue moon, upper left.
    cx, cy, r = 7.0, 8.5, 2.8
    dx = xx - cx; dy = yy - cy; d2 = dx*dx + dy*dy
    disc = d2 <= r*r
    light = 0.55 + 0.6 * (-dx*0.65 - dy*0.55) / r
    moon = dither_ramp(light, ['#3B4668', '#6C7CA8', '#A7B5D8', '#DCE4FB'])
    bg[disc] = moon[disc]
    # crescent shadow
    sh = ((xx - (cx - 1.1))**2 + (yy - (cy - 0.9))**2) <= (r - 0.4)**2
    bg[disc & ~sh] = hx('#DCE4FB')
    bg[disc & sh] = hx('#1A2440')

    # Mars, upper right, partly behind the portrait.
    cx, cy, r = 69.0, 21.0, 10.8
    dx = xx - cx; dy = yy - cy; d2 = dx*dx + dy*dy
    disc = d2 <= r*r
    nx = dx / r; ny = dy / r
    nz = np.sqrt(np.clip(1 - nx*nx - ny*ny, 0, 1))
    # light from upper-left-front
    lv = -0.58*nx - 0.58*ny + 0.58*nz
    t = np.clip((lv + 0.12) / 1.18, 0, 1) * 0.96 + 0.02
    mars = dither_ramp(t, ['#2E1228', '#4E1C2C', '#792A2B', '#A83E2C', '#D25B31', '#EF8043', '#FFAE63'])
    bg[disc] = mars[disc]
    # Craters: dark bowl, warm lower-right lip.
    craters = [(65, 17, 1.25), (72, 24, 1.15), (68, 27, 0.95), (74, 18, 0.85), (63, 23, 0.8)]
    for ccx, ccy, cr in craters:
        dd = (xx-ccx)**2 + (yy-ccy)**2
        bg[disc & (dd <= cr*cr)] = hx('#5B1F2D')
        bg[disc & ((xx-ccx-0.9)**2 + (yy-ccy-0.8)**2 <= (cr*0.65)**2)] = hx('#D25B31')
    # Polar cap pixels near the top.
    for px, py, col in [(65,12,'#F4C9B8'), (66,11,'#FFE2CE'), (67,11,'#FFE2CE'), (68,12,'#EAA38F'), (66,12,'#FAD0B9'), (64,13,'#D88C78')]:
        if disc[py, px]: bg[py, px] = hx(col)
    # Rim light on lit edge.
    rim = disc & ~(((xx-cx-0.9)**2 + (yy-cy-0.9)**2) <= r*r)
    bg[rim] = hx('#FFB15C')

    # Tiny distant stars. Deterministic seed.
    rng = random.Random(20261218)
    occupied = disc.copy()  # don't put stars on Mars
    # exclude moon
    occupied |= (((xx-7.0)**2 + (yy-8.5)**2) <= 3.2**2)
    palette = ['#DCE4FB', '#DCE4FB', '#A9B6D1', '#8E9BC0', '#5AD7FF', '#FFD166', '#F7F9FF']
    stars = []
    tries = 0
    while len(stars) < 46 and tries < 3000:
        tries += 1
        x = rng.randrange(1, W-1); y = rng.randrange(1, 60)
        if occupied[y, x]: continue
        # keep density a little lower near the top so it doesn't feel noisy
        if any(abs(x-sx) + abs(y-sy) < 2 for sx, sy, *_ in stars): continue
        col = rng.choice(palette)
        stars.append((x, y, col))
        occupied[y, x] = True
    for x, y, col in stars:
        bg[y, x] = hx(col)

    # Three hand-placed 4-point twinkles.
    twinkles = [(4, 15, '#F7F9FF', '#8E9BC0'), (74, 5, '#F7F9FF', '#5AD7FF'), (4, 43, '#FFE2CE', '#FFB15C'), (77, 53, '#DCE4FB', '#5AD7FF')]
    for x, y, c, arm in twinkles:
        if 1 <= x < W-1 and 1 <= y < H-1:
            bg[y, x] = hx(c)
            for ax, ay in ((x-1,y),(x+1,y),(x,y-1),(x,y+1)):
                bg[ay, ax] = hx(arm)
    return bg, stars, twinkles

ROCKET = [
    "...A...",
    "..AAA..",
    "..AWA..",
    ".AWWWA.",
    ".AWCWA.",
    ".AWCWA.",
    ".AWWWA.",
    ".AWWWA.",
    "AWWWWWA",
    "AAWWWAA",
    ".AWWWA.",
    "..WWW..",
    "..FfF..",
    "..FfF..",
    "...f...",
]
ROCKET_COLORS = {'A': '#FF6B3D', 'W': '#F7F9FF', 'C': '#5AD7FF', 'F': '#FFD166', 'f': '#FF8A4C'}

TRAIL = [
    (12, 37, '#F7F9FF'), (11, 38, '#A9B6D1'), (12, 38, '#5AD7FF'),
    (11, 40, '#DCE4FB'), (10, 41, '#586482'), (10, 42, '#A9B6D1'),
    (9, 44, '#5AD7FF'), (8, 45, '#DCE4FB'), (8, 46, '#586482'),
    (7, 47, '#A9B6D1'), (6, 48, '#586482'), (6, 50, '#8E9BC0'),
    (5, 51, '#586482'), (4, 52, '#A9B6D1'), (3, 54, '#586482'),
    (2, 55, '#3A4668'), (1, 57, '#2E3856'), (3, 57, '#3A4668'),
]

def make_rocket_layer():
    arr = np.zeros((H, W, 4), dtype=np.uint8)
    ox, oy = 8, 22
    for j, row in enumerate(ROCKET):
        for i, ch in enumerate(row):
            if ch != '.':
                arr[oy+j, ox+i, :3] = hx(ROCKET_COLORS[ch]).astype(np.uint8)
                arr[oy+j, ox+i, 3] = 255
    return arr

def build():
    (ROOT / 'work').mkdir(exist_ok=True)
    bg, stars, twinkles = make_background()
    subject = Image.open(ASSETS / 'musk-subject.png').convert('RGBA')
    sub = np.array(subject)
    # bg layer, no subject, no rocket
    Image.fromarray(np.rint(bg).clip(0,255).astype(np.uint8)).save(ASSETS / 'musk-bg-80x90.png')

    # full scene: background + subject + rocket + trail
    scene = bg.copy()
    a = sub[..., 3:4].astype(np.float32) / 255.0
    scene = sub[..., :3].astype(np.float32) * a + scene * (1 - a)
    # trail first (behind rocket)
    for x, y, c in TRAIL:
        scene[y, x] = hx(c)
    rocket = make_rocket_layer()
    rmask = rocket[..., 3] > 0
    scene[rmask] = rocket[..., :3][rmask].astype(np.float32)
    scene_u8 = np.rint(scene).clip(0, 255).astype(np.uint8)
    Image.fromarray(scene_u8).save(ASSETS / 'musk-scene-80x90.png')
    Image.fromarray(scene_u8).resize((W*10, H*10), Image.Resampling.NEAREST).save(ROOT / 'work' / 'scene-preview@10.png')

    # export rocket layer as its own small sprite
    ys, xs = np.where(rmask)
    rx0, ry0, rx1, ry1 = map(int, (xs.min(), ys.min(), xs.max()+1, ys.max()+1))
    Image.fromarray(rocket[ry0:ry1, rx0:rx1]).save(ASSETS / 'musk-rocket.png')

    # metadata used by the interactive page
    meta = {
        'width': W, 'height': H,
        'rocket': {'x': rx0, 'y': ry0, 'w': rx1-rx0, 'h': ry1-ry0},
        'trail': TRAIL,
        'twinkles': twinkles,
        'stars': stars,
        'blink': [
            {'x': 31, 'y': 33, 'w': 6, 'h': 3, 'skin': ['#D08C75', '#E1A288', '#B97563'], 'lash': '#835048'},
            {'x': 47, 'y': 34, 'w': 6, 'h': 3, 'skin': ['#D08C75', '#E1A288', '#B97563'], 'lash': '#835048'},
        ],
    }
    (ASSETS / 'musk-scene.json').write_text(json.dumps(meta, ensure_ascii=False, indent=2), encoding='utf-8')
    print('scene saved; unique colours:', len(np.unique(scene_u8.reshape(-1, 3), axis=0)))

if __name__ == '__main__':
    build()
