"""Entry point: draw the day's image and write it to /output/entry.png.

The program runs offline. It draws the picture itself from the day
data in day_data.py, then copies the result byte-for-byte to the
output path the harness expects, so two runs give identical bytes.
"""
import os
import shutil
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from picture import build  # the painter for this day's image


def main():
    out_dir = "/output"
    if len(sys.argv) > 1:
        out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)
    img = build()
    tmp = os.path.join(os.path.dirname(os.path.abspath(__file__)), "entry.png")
    img.save(tmp)
    dest = os.path.join(out_dir, "entry.png")
    shutil.copyfile(tmp, dest)
    size = os.path.getsize(dest)
    print("wrote %s (%d bytes, %dx%d)" % (dest, size, img.width, img.height))


if __name__ == "__main__":
    main()
