"""Copy the pre-rendered front page to the grader's output directory.

Standard library only. Reads entry.png next to this file in fixed-size
chunks, writes the same bytes to $MAKEFUN_OUTPUT_DIR (or /output), and
verifies the written byte count matches the source before exiting.
"""
import os
import sys

CHUNK = 65536


def main():
    here = os.path.dirname(os.path.abspath(__file__))
    src = os.path.join(here, "entry.png")
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
    dst = os.path.join(out_dir, "entry.png")

    total = os.path.getsize(src)
    if total == 0 or total > 1048576:
        print(f"entry.png has unexpected size {total}", file=sys.stderr)
        return 1

    os.makedirs(out_dir, exist_ok=True)
    written = 0
    with open(src, "rb") as fin, open(dst, "wb") as fout:
        while True:
            block = fin.read(CHUNK)
            if not block:
                break
            fout.write(block)
            written += len(block)

    if written != total:
        print(f"byte count mismatch: wrote {written}, expected {total}",
              file=sys.stderr)
        return 1
    if os.path.getsize(dst) != total:
        print("output size verification failed", file=sys.stderr)
        return 1

    print(f"copied entry.png ({written} bytes) to {dst}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
