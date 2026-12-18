"""Turn the Colorado 2022 reference into a hand-tuned 80x90 pixel sprite.
Run from repository root: python pixel-musk/tools/build_subject.py
"""
from pathlib import Path
from PIL import Image
import numpy as np

ROOT = Path(__file__).resolve().parent.parent
W, H = 80, 90

# Deliberate 16-bit palette. All colours in the finished sprite come from this list.
PALETTE = {
    'ink':    ['#05070F', '#080C18', '#0D1324'],
    'suit':   ['#050812', '#0A1020', '#10182D', '#18233F', '#223255', '#304670', '#46618F', '#6D8BB8'],
    'hair':   ['#120E14', '#1D161D', '#2C2025', '#3E2B2C', '#533835', '#6C4A40'],
    'skin':   ['#4A3032', '#65413D', '#835048', '#A05F52', '#B97563', '#D08C75', '#E1A288', '#F0B99F', '#FAD0B9', '#FFE2CE'],
    'shirt':  ['#657597', '#8D9FC4', '#B7C4E3', '#DBE4FB', '#F7F9FF'],
    'neutral':['#111521', '#222A42', '#586482', '#A9B6D1', '#EEF3FF'],
}

def hex2rgb(h):
    return np.array([int(h[i:i+2], 16) for i in (1, 3, 5)], dtype=np.float32)

def ramp_map(values, ramp, lo, hi):
    """Map scalar values linearly into a colour ramp, clipped to its ends."""
    cols = np.array([hex2rgb(h) for h in ramp], dtype=np.float32)
    t = np.clip((values - lo) / max(hi - lo, 1e-6), 0, 1)
    idx = np.rint(t * (len(cols) - 1)).astype(int)
    return cols[idx]

def build():
    (ROOT / 'work').mkdir(exist_ok=True)
    src = Image.open(ROOT / 'work' / 'crop3.png').convert('RGB')
    assert src.size == (W, H), src.size
    mask = Image.open(ROOT / 'work' / 'mask3_80x90.png').convert('L').resize((W, H), Image.Resampling.BOX)
    rgb = np.asarray(src, dtype=np.float32)
    alpha = np.asarray(mask, dtype=np.float32) / 255.0
    subject = alpha > 0.50
    r, g, b = rgb[..., 0], rgb[..., 1], rgb[..., 2]
    lum = (0.299 * r + 0.587 * g + 0.114 * b) / 255.0
    sat = rgb.max(axis=2) - rgb.min(axis=2)
    yy, xx = np.indices((H, W))
    out = np.zeros((H, W, 3), dtype=np.float32)

    # Warm/cool classification of the photo's pixels.
    skin_like = (r > g + 10) & (r > b + 10) & (lum > 0.10)
    suit_zone = (yy >= 67) & (~skin_like)
    # Hair is a geometric zone as well as a colour: warm hair highlights should
    # stay in the espresso ramp instead of turning into skin tones.
    hair_zone = (yy < 13) | ((yy < 31) & ((xx < 25) | (xx > 58)) & (lum < 0.65))
    shirt_like = suit_zone & (lum >= 0.50) & (sat < 75)
    suit_like = suit_zone & (~shirt_like)
    neutral_like = subject & (~skin_like) & (~suit_zone) & (~hair_zone)

    # Jacket: squeeze the dark photographic range into a readable navy ramp.
    suit_lo, suit_hi = 0.0, 0.22
    m = subject & suit_like
    out[m] = ramp_map(lum[m], PALETTE['suit'], suit_lo, suit_hi)

    # White shirt: crisp cool greys.
    m = subject & shirt_like
    out[m] = ramp_map(lum[m], PALETTE['shirt'], 0.55, 0.99)

    # Hair / eyebrows: warm espresso ramp.
    m = subject & hair_zone
    out[m] = ramp_map(lum[m], PALETTE['hair'], 0.0, 0.55)

    # Skin: peach ramp.  Use a gamma curve so mid-tones stay readable.
    m = subject & skin_like & (~suit_zone) & (~hair_zone)
    t = np.clip((lum[m] - 0.03) / 0.90, 0, 1) ** 0.92
    cols = np.array([hex2rgb(h) for h in PALETTE['skin']], dtype=np.float32)
    out[m] = cols[np.rint(t * (len(cols) - 1)).astype(int)]

    # Eyes, teeth, collar and neutral highlights.
    m = subject & neutral_like
    out[m] = ramp_map(lum[m], PALETTE['neutral'], 0.02, 0.98)

    # 1px silhouette outline (outside the subject) so the figure pops from space.
    outline = np.zeros((H, W), dtype=bool)
    for dy, dx in ((1, 0), (-1, 0), (0, 1), (0, -1)):
        shifted = np.roll(subject, (dy, dx), axis=(0, 1))
        outline |= shifted & (~subject)
    # keep edges of frame clean
    outline[0, :] = outline[-1, :] = False
    outline[:, 0] = outline[:, -1] = False
    out[outline] = hex2rgb('#05070F')

    rgba = np.zeros((H, W, 4), dtype=np.uint8)
    rgba[..., :3] = np.rint(out).clip(0, 255).astype(np.uint8)
    rgba[..., 3] = np.where(subject | outline, 255, 0).astype(np.uint8)
    Image.fromarray(rgba, 'RGBA').save(ROOT / 'assets' / 'musk-subject.png')

    # A preview on the intended night-blue so progress can be reviewed.
    bg = np.zeros((H, W, 3), dtype=np.float32); bg[:] = hex2rgb('#0A0F24')
    a = (rgba[..., 3:4].astype(np.float32) / 255.0)
    comp = rgba[..., :3].astype(np.float32) * a + bg * (1 - a)
    Image.fromarray(np.rint(comp).clip(0, 255).astype(np.uint8)).save(ROOT / 'work' / 'subject-preview.png')
    print('saved subject', int((rgba[..., 3] > 0).sum()), 'opaque pixels')
    # Report palette actually used.
    cols = {tuple(c) for c in rgba[rgba[..., 3] > 0][:, :3]}
    print('unique colours:', len(cols))

if __name__ == '__main__':
    build()
