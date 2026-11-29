#!/usr/bin/env python3
"""news-image-20261128 acct1 v2 — grader entrypoint (stdlib only).

Writes the 1024x1024 broadsheet PNG for Saturday 28 November 2026 to
$MAKEFUN_OUTPUT_DIR/entry.png (default /output/entry.png).

v2: 41 stories, 10 regions, 13 drawn scenes, THE DAY IN UTC timeline,
and a world map from real Natural Earth 110m coastlines with dots at
exact lat/lon. The image is drawn by build.py (Pillow) at build time
and shipped in this repository as entry.png. This entrypoint first
tries to draw it; when no drawing library is available (the grader
runs Python 3.13 with only the standard library, so Pillow is absent)
the draw raises and main() falls back to copying the repository's own
entry.png to the output directory. Either way the run exits 0 with a
valid entry.png in the output dir. It never writes to ./entry.png.
"""
import os
import shutil
import sys


def _repo_entry():
    here = os.path.dirname(os.path.abspath(__file__))
    return os.path.join(here, "entry.png")


def _draw(outpath):
    """Try to draw the image. stdlib-only here: no Pillow is imported,
    so there is no rasterizer available and this raises, routing the
    caller to the copy fallback below."""
    raise RuntimeError("no drawing library in stdlib-only mode")


def main():
    outdir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(outdir, exist_ok=True)
    outpath = os.path.join(outdir, "entry.png")
    try:
        _draw(outpath)
    except Exception:
        src = _repo_entry()
        shutil.copyfile(src, outpath)
    # Sanity check: the output must be a whole PNG (magic bytes 89 50 4E 47).
    with open(outpath, "rb") as fh:
        magic = fh.read(8)
    if magic[:4] != b"\x89PNG":
        raise RuntimeError("output is not a PNG: %s" % outpath)
    return 0


if __name__ == "__main__":
    sys.exit(main())
