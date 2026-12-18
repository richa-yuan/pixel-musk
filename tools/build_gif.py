"""Render a compact, seamlessly looping GIF of the pixel Musk scene."""
from pathlib import Path
import json, math, random
from PIL import Image, ImageSequence
import numpy as np

ROOT = Path(__file__).resolve().parent.parent
A = ROOT / 'assets'
W, H = 80, 90
SCALE = 5
FPS = 16.6667
FRAME_MS = 60
N_FRAMES = 66  # 3.96 s loop

def hx(s):
    return np.array([int(s[i:i+2], 16) for i in (1, 3, 5)], dtype=np.uint8)

def main():
    meta = json.loads((A / 'musk-scene.json').read_text())
    bg = Image.open(A / 'musk-bg-80x90.png').convert('RGB')
    subject = Image.open(A / 'musk-subject.png').convert('RGBA')
    rocket = Image.open(A / 'musk-rocket.png').convert('RGBA')
    sub = np.array(subject)
    alpha = sub[..., 3:4].astype(np.float32) / 255.0
    sub_rgb = sub[..., :3].astype(np.float32)
    bg_arr = np.array(bg).astype(np.float32)
    rocket_arr = np.array(rocket)

    # Static composite = bg + subject.
    base = sub_rgb * alpha + bg_arr * (1 - alpha)

    # Scene without the parked rocket/trail (bg + subject).
    # Exhaust particles + twinkle alpha are painted per frame.

    launch_start = 0.90
    launch_duration = 1.90
    rocket_x0, rocket_y0 = meta['rocket']['x'], meta['rocket']['y']
    particles = []
    rng = random.Random(42)
    frames = []

    for fi in range(N_FRAMES):
        t = fi * FRAME_MS / 1000.0
        frame = base.copy()

        # Twinkles: deterministic pulse, same spirit as the web page.
        for (x, y, core, arm) in meta['twinkles']:
            phase = (x * 7 + y * 11) % 13
            a = 0.55 + 0.45 * math.sin(t * 2.0 + phase)
            if a > 0.2:
                frame[y, x] = hx(core) * a + frame[y, x] * (1 - a)
                for ax, ay in ((x-1,y),(x+1,y),(x,y-1),(x,y+1)):
                    frame[ay, ax] = hx(arm) * (a * 0.62) + frame[ay, ax] * (1 - a * 0.62)

        # Is a launch active?
        lt = (t - launch_start) / launch_duration
        active = 0 <= lt < 1.26
        rocket_pos = None

        if active:
            # Fade the parked trail during the first moments.
            fade = max(0.0, 1.0 - lt * 2.4)
            if fade > 0.01:
                for (x, y, c) in meta['trail']:
                    frame[y, x] = hx(c) * fade + frame[y, x] * (1 - fade)
            if lt < 0.96:
                e = max(0.0, lt) ** 2.08
                rx = round(rocket_x0 + math.sin(lt * math.pi * 2.2) * 2.1 - e * 5)
                ry = round(rocket_y0 - e * 66)
                rocket_pos = (rx, ry)
                if lt < 0.84:
                    for _ in range(2):
                        r = rng.random()
                        c = '#FFD166' if r < .30 else '#FF8A4C' if r < .56 else '#F7F9FF' if r < .78 else '#5AD7FF' if r < .92 else '#8E9BC0'
                        particles.append({'x': rx + 2.4 + (rng.random()*2-1)*1.7,
                                          'y': ry + 14 + rng.random()*2.2,
                                          'vx': (rng.random()*2-1)*.38, 'vy': .3 + rng.random()*.58,
                                          'life': 1.0, 'decay': 1/(.5 + rng.random()*.55), 'c': c})
        else:
            # Parked trail and rocket.
            for (x, y, c) in meta['trail']:
                frame[y, x] = hx(c)
            rh, rw = rocket_arr.shape[:2]
            a = rocket_arr[..., 3:4].astype(np.float32) / 255.0
            frame[rocket_y0:rocket_y0+rh, rocket_x0:rocket_x0+rw] = (
                rocket_arr[..., :3].astype(np.float32) * a + frame[rocket_y0:rocket_y0+rh, rocket_x0:rocket_x0+rw] * (1 - a)
            )

        # Composite subject over background and rocket (rocket path stays left of head).
        # NOTE: base already includes subject; re-apply only if rocket overlaps (it doesn't).
        # Blink windows.
        blinking = (0.38 <= t <= 0.53) or (2.90 <= t <= 3.05) or (3.48 <= t <= 3.62)
        if blinking:
            for b in meta['blink']:
                x, y, w = b['x'], b['y'], b['w']
                frame[y:y+1, x:x+w] = hx(b['skin'][0])
                frame[y+1:y+2, x:x+w] = hx(b['skin'][1])
                frame[y+2:y+3, x:x+w] = hx(b['skin'][2])
                frame[y+2:y+3, x+1:x+w-1] = hx(b['lash'])

        # Particles.
        for p in particles:
            p['x'] += p['vx']; p['y'] += p['vy']; p['vy'] += .012
            p['vx'] += math.sin((p['y'] + p['x']) * .42) * .008
            p['life'] -= p['decay'] * (FRAME_MS / 1000.0)
            yy, xx = int(round(p['y'])), int(round(p['x']))
            if p['life'] > 0 and 0 <= yy < H and 0 <= xx < W:
                a = min(1.0, p['life'] * 1.5)
                frame[yy, xx] = hx(p['c']) * a + frame[yy, xx] * (1 - a)
        particles = [p for p in particles if p['life'] > 0 and -2 < p['y'] < H + 2]

        # Moving rocket.
        if rocket_pos:
            rx, ry = rocket_pos
            rh, rw = rocket_arr.shape[:2]
            a = rocket_arr[..., 3:4].astype(np.float32) / 255.0
            y0, x0 = max(0, ry), max(0, rx)
            y1, x1 = min(H, ry + rh), min(W, rx + rw)
            if y1 > y0 and x1 > x0:
                ra = rocket_arr[y0-ry:y1-ry, x0-rx:x1-rx, 3:4].astype(np.float32) / 255.0
                rr = rocket_arr[y0-ry:y1-ry, x0-rx:x1-rx, :3].astype(np.float32)
                frame[y0:y1, x0:x1] = rr * ra + frame[y0:y1, x0:x1] * (1 - ra)
            # Engine flicker pixels.
            for dx, dy, c in [(3, 15, '#FFD166' if (fi // 2) % 2 else '#FF8A4C'), (2, 14, '#FFD166'), (4, 14, '#FF8A4C')]:
                yy, xx = ry + dy, rx + dx
                if 0 <= yy < H and 0 <= xx < W:
                    frame[yy, xx] = hx(c)

        img = Image.fromarray(np.rint(frame).clip(0, 255).astype(np.uint8), 'RGB')
        frames.append(img.resize((W * SCALE, H * SCALE), Image.Resampling.NEAREST))

    out = ROOT / 'pixel-musk.gif'
    frames[0].save(out, save_all=True, append_images=frames[1:], duration=FRAME_MS, loop=0,
                   optimize=True, disposal=2)
    # A static 800x900 PNG of the hero scene (poster art without typography).
    Image.open(A / 'musk-scene-80x90.png').convert('RGB').resize((800, 900), Image.Resampling.NEAREST).save(ROOT / 'pixel-musk-scene.png', optimize=True)
    print('gif frames', len(frames), 'size', out.stat().st_size, 'bytes', 'scene png', (ROOT / 'pixel-musk-scene.png').stat().st_size)

if __name__ == '__main__':
    main()
