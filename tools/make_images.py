"""Make Instagram-ready copies of the Life of P worksheet pins.

The pins on the worksheets site are 2:3 (800x1200), which Instagram does not accept in a
carousel. Each pin is scaled to 1350 px high and centred on a 1080x1350 (4:5) canvas filled
with the pin's own yellow background, so the result looks seamless.

Usage: python make_images.py <pins folder> <output folder>
Only pins that have no copy yet are converted; add --all to redo every image.
"""
import os
import sys

from PIL import Image

W, H = 1080, 1350


def convert(src, dst):
    im = Image.open(src).convert("RGB")
    bg = im.getpixel((2, 2))
    scale = H / im.height
    im = im.resize((round(im.width * scale), H), Image.LANCZOS)
    if im.width > W:  # an unusually wide pin: fit by width instead
        scale = W / im.width
        im = im.resize((W, round(im.height * scale)), Image.LANCZOS)
    canvas = Image.new("RGB", (W, H), bg)
    canvas.paste(im, ((W - im.width) // 2, (H - im.height) // 2))
    canvas.save(dst, "JPEG", quality=88, optimize=True, progressive=True)


def main():
    src_dir, out_dir = sys.argv[1], sys.argv[2]
    os.makedirs(out_dir, exist_ok=True)
    made = 0
    for name in sorted(os.listdir(src_dir)):
        if not name.lower().endswith(".jpg"):
            continue
        src, dst = os.path.join(src_dir, name), os.path.join(out_dir, name)
        if os.path.exists(dst) and "--all" not in sys.argv:
            continue
        convert(src, dst)
        made += 1
    print(f"{made} new or updated images in {out_dir}")


if __name__ == "__main__":
    main()
