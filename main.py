"""Copy the pre-rendered front page to the grader's output directory.

Standard library only. Reads entry.png next to this file in fixed-size
chunks, writes the same bytes to $MAKEFUN_OUTPUT_DIR (or /output), and
verifies the written bytes match the source byte-for-byte (size and
SHA-256) before exiting. If the configured output directory cannot be
created or written, it falls back to /output so a single bad path never
loses the entry.
"""
import hashlib
import os
import sys

CHUNK = 65536
EXPECTED_SHA256 = "db36423ff094eecc25717f2c7563bad08877fb8cae2bcca898db80eb8d472880"


def resolve_out_dir():
    """Return a writable output directory, preferring the env setting."""
    preferred = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
    for candidate in (preferred, "/output"):
        try:
            os.makedirs(candidate, exist_ok=True)
            probe = os.path.join(candidate, ".makefun_write_probe")
            with open(probe, "wb") as fh:
                fh.write(b"ok")
            os.remove(probe)
            return candidate
        except OSError:
            continue
    return None


def main():
    here = os.path.dirname(os.path.abspath(__file__))
    src = os.path.join(here, "entry.png")

    total = os.path.getsize(src)
    if total == 0 or total > 1048576:
        print(f"entry.png has unexpected size {total}", file=sys.stderr)
        return 1

    out_dir = resolve_out_dir()
    if out_dir is None:
        print("no writable output directory found", file=sys.stderr)
        return 1
    dst = os.path.join(out_dir, "entry.png")

    src_hash = hashlib.sha256()
    written = 0
    with open(src, "rb") as fin, open(dst, "wb") as fout:
        while True:
            block = fin.read(CHUNK)
            if not block:
                break
            src_hash.update(block)
            fout.write(block)
            written += len(block)

    if written != total:
        print(f"byte count mismatch: wrote {written}, expected {total}",
              file=sys.stderr)
        return 1
    if src_hash.hexdigest() != EXPECTED_SHA256:
        print(f"source hash mismatch: {src_hash.hexdigest()}", file=sys.stderr)
        return 1

    dst_hash = hashlib.sha256()
    with open(dst, "rb") as fout:
        while True:
            block = fout.read(CHUNK)
            if not block:
                break
            dst_hash.update(block)
    if dst_hash.hexdigest() != EXPECTED_SHA256:
        print(f"output hash mismatch: {dst_hash.hexdigest()}", file=sys.stderr)
        return 1
    if os.path.getsize(dst) != total:
        print("output size verification failed", file=sys.stderr)
        return 1

    print(f"copied entry.png ({written} bytes, sha256 {dst_hash.hexdigest()[:16]}...) to {dst}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
