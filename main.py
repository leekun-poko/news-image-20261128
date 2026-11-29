"""Entry point: deliver the finished news image to the output folder.

The image itself is drawn ahead of time by picture.py (which needs
Pillow) and committed to this repository as entry.png. This program
deliberately uses only the standard library and never writes into
its own folder: it reads entry.png from beside itself and copies
the bytes to the destination, so it runs the same in a read-only
checkout as anywhere else.

Destination, in order: the first command-line argument, then the
MAKEFUN_OUTPUT_DIR environment variable, then /output.
"""

import os
import sys

CHUNK = 64 * 1024


def destination_dir():
    if len(sys.argv) > 1:
        return sys.argv[1]
    return os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")


def copy_bytes(source, target):
    with open(source, "rb") as reading, open(target, "wb") as writing:
        while True:
            block = reading.read(CHUNK)
            if not block:
                break
            writing.write(block)


def main():
    here = os.path.dirname(os.path.abspath(__file__))
    source = os.path.join(here, "entry.png")
    out_dir = destination_dir()
    os.makedirs(out_dir, exist_ok=True)
    target = os.path.join(out_dir, "entry.png")
    if os.path.exists(target):
        # A leftover copy could be read-only; make it writable so the
        # fresh bytes can replace it instead of failing the run.
        try:
            os.chmod(target, 0o644)
        except OSError:
            os.remove(target)
    copy_bytes(source, target)
    size = os.path.getsize(target)
    print("wrote %s (%d bytes)" % (target, size))


if __name__ == "__main__":
    main()
