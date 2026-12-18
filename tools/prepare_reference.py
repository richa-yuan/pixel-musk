"""Crop the reference and person mask to the final 80x90 artboard."""
from pathlib import Path
from PIL import Image, ImageEnhance

ROOT = Path(__file__).resolve().parent.parent
BOX = (35, 15, 835, 915)  # 800x900 = exactly 10x the 80x90 artboard
W, H = 80, 90

def main():
    (ROOT / 'work').mkdir(exist_ok=True)
    src = Image.open(ROOT / 'reference' / 'elon-musk-colorado-2022.jpg').convert('RGB')
    mask = Image.open(ROOT / 'reference' / 'person-mask-907x1197.png').convert('L')
    assert src.size == (907, 1197), src.size
    assert mask.size == (907, 1197), mask.size
    crop = src.crop(BOX)
    crop = ImageEnhance.Contrast(crop).enhance(1.06)
    crop = ImageEnhance.Color(crop).enhance(1.10)
    crop = ImageEnhance.Sharpness(crop).enhance(1.15)
    crop.resize((W, H), Image.Resampling.LANCZOS).save(ROOT / 'work' / 'crop3.png')
    mask.crop(BOX).resize((W, H), Image.Resampling.BOX).save(ROOT / 'work' / 'mask3_80x90.png')
    print('prepared 80x90 crop + mask from', src.size)

if __name__ == '__main__':
    main()
