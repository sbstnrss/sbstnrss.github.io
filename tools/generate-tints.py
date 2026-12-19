#!/usr/bin/env python3
"""Generate the dominant-colour tint for every image in assets/img.

For each raster original (jpg/png/gif/webp) this determines the image's average
colour and stamps it onto every matching ``<img>`` in the site's HTML as a
``data-tint="#rrggbb"`` attribute. ``tint.js`` fills a frame with that inline
colour while the full image loads — a flat-colour variant of the manu.ninja
dominant-colour LQIP technique, with no per-image network request, so nothing
competes with the real images.

The colours are cached in ``assets/img/tints.json`` (relative source path ->
``#rrggbb``) so a re-run only shells out to ``sips`` for images that are new or
newer than the cache. An image whose colour cannot be determined falls back to a
light grey and is reported.

Pure standard library + macOS ``sips`` (which downscales to 1x1 to average the
colour) — no ImageMagick / Pillow required. Run via ``make tints``.
"""

import json
import os
import re
import struct
import subprocess
import sys
import tempfile
import zlib

# Repo root and the directory holding the per-project image folders.
REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ASSETS = os.path.join(REPO, "assets", "img")
CACHE = os.path.join(ASSETS, "tints.json")

SOURCE_EXTS = (".jpg", ".jpeg", ".png", ".gif", ".webp")

# Fallback tint for (near-)transparent images and for any image whose colour
# cannot be read, so transparent logos and unreadable files get a neutral
# skeleton backdrop instead of an arbitrary colour bleeding through them.
NEUTRAL = "#dddddd"


def sips_pixel_png(src, dst):
    """Downscale ``src`` to a 1x1 PNG at ``dst`` (that pixel is the average colour)."""
    result = subprocess.run(
        ["sips", "-z", "1", "1", src, "-s", "format", "png", "--out", dst],
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
    )
    if result.returncode != 0:
        raise ValueError("sips exited %d (unreadable image?)" % result.returncode)


def read_png_pixel(path):
    """Return ``#rrggbb`` for a 1x1 PNG, honouring the IHDR colour type.

    Handles the colour types sips emits for a 1x1 image at 8-bit depth:
    grayscale (0), RGB (2), palette (3), grayscale+alpha (4), RGBA (6).
    Mostly-transparent pixels fall back to the neutral tint.
    """
    data = open(path, "rb").read()
    if data[:8] != b"\x89PNG\r\n\x1a\n":
        raise ValueError("not a PNG: %s" % path)

    color_type = bit_depth = None
    palette = b""
    idat = b""
    i = 8
    while i < len(data):
        (length,) = struct.unpack(">I", data[i:i + 4])
        ctype = data[i + 4:i + 8]
        chunk = data[i + 8:i + 8 + length]
        if ctype == b"IHDR":
            bit_depth = chunk[8]
            color_type = chunk[9]
        elif ctype == b"PLTE":
            palette = chunk
        elif ctype == b"IDAT":
            idat += chunk
        elif ctype == b"IEND":
            break
        i += 12 + length

    if bit_depth != 8:
        raise ValueError("unsupported bit depth %r in %s" % (bit_depth, path))

    raw = zlib.decompress(idat)
    px = raw[1:]  # drop the per-row filter byte (row 0 of a 1x1 image)

    if color_type == 2:            # RGB
        return "#%02x%02x%02x" % (px[0], px[1], px[2])
    if color_type == 6:            # RGBA
        if px[3] < 128:
            return NEUTRAL
        return "#%02x%02x%02x" % (px[0], px[1], px[2])
    if color_type == 0:            # grayscale
        return "#%02x%02x%02x" % (px[0], px[0], px[0])
    if color_type == 4:            # grayscale + alpha
        if px[1] < 128:
            return NEUTRAL
        return "#%02x%02x%02x" % (px[0], px[0], px[0])
    if color_type == 3:            # palette
        idx = px[0]
        return "#%02x%02x%02x" % (palette[idx * 3], palette[idx * 3 + 1], palette[idx * 3 + 2])

    raise ValueError("unsupported PNG colour type %r in %s" % (color_type, path))


def average_color(src):
    """Return the average colour of an image as ``#rrggbb``."""
    with tempfile.NamedTemporaryFile(suffix=".png", delete=False) as tmp:
        tmp_png = tmp.name
    try:
        sips_pixel_png(src, tmp_png)
        return read_png_pixel(tmp_png)
    finally:
        os.unlink(tmp_png)


# One <img ...> tag (attribute values are quoted and contain no ">", so this is
# safe for the site's single-line image tags).
IMG_TAG_RE = re.compile(r"<img\b[^>]*>")
SRC_ATTR_RE = re.compile(r'\bsrc="([^"]+)"')
DATA_TINT_RE = re.compile(r'\s*data-tint="[^"]*"')

HEX_COLOR_RE = re.compile(r"^#[0-9a-f]{6}$")


def load_cache():
    """Return the cached ``relative path -> #rrggbb`` map, or an empty one."""
    if not os.path.exists(CACHE):
        return {}
    try:
        with open(CACHE, encoding="utf-8") as fh:
            cached = json.load(fh)
    except (OSError, ValueError) as exc:
        print("  cache unreadable (%s), rebuilding" % exc, file=sys.stderr)
        return {}
    # Ignore anything that is not a plain hex colour, so a corrupted entry is
    # recomputed instead of being stamped into the HTML.
    return {k: v for k, v in cached.items()
            if isinstance(v, str) and HEX_COLOR_RE.match(v)}


def save_cache(colors):
    """Write the colour cache, sorted so the file diffs cleanly."""
    with open(CACHE, "w", encoding="utf-8") as fh:
        json.dump(colors, fh, indent=2, sort_keys=True)
        fh.write("\n")


def sync_html(colors):
    """Stamp ``data-tint="#rrggbb"`` onto every <img> whose src has a known colour.

    ``colors`` maps a repo-relative source path to its ``#rrggbb``. Idempotent:
    an existing data-tint is replaced, so re-running produces no further changes.
    Returns the number of attributes written.
    """
    def patch_tag(match):
        tag = match.group(0)
        src_match = SRC_ATTR_RE.search(tag)
        if not src_match:
            return tag
        hexcolor = colors.get(src_match.group(1))
        if not hexcolor:
            return tag
        tag = DATA_TINT_RE.sub("", tag)          # drop any stale data-tint
        src_match = SRC_ATTR_RE.search(tag)      # re-locate (tag may have shifted)
        end = src_match.end()
        return tag[:end] + ' data-tint="%s"' % hexcolor + tag[end:]

    written = 0
    for name in sorted(os.listdir(REPO)):
        if not name.endswith(".html"):
            continue
        path = os.path.join(REPO, name)
        original = open(path, encoding="utf-8").read()
        patched, _ = IMG_TAG_RE.subn(patch_tag, original)
        if patched != original:
            open(path, "w", encoding="utf-8").write(patched)
        written += sum(1 for _ in DATA_TINT_RE.finditer(patched))
    return written


def iter_sources():
    """Yield every source image under assets/img as a repo-relative path."""
    for root, _dirs, files in os.walk(ASSETS):
        for name in files:
            if os.path.splitext(name.lower())[1] in SOURCE_EXTS:
                path = os.path.join(root, name)
                yield os.path.relpath(path, REPO).replace(os.sep, "/")


def main():
    if not os.path.isdir(ASSETS):
        sys.exit("assets/img not found at %s" % ASSETS)

    cached = load_cache()
    # An image is recomputed when it has no cached colour or was modified after
    # the cache was last written.
    cache_mtime = os.path.getmtime(CACHE) if os.path.exists(CACHE) else 0

    colors = {}    # repo-relative source path -> #rrggbb, stamped into the HTML
    failures = set()
    made = skipped = 0
    for rel in sorted(iter_sources()):
        src = os.path.join(REPO, rel)
        if rel in cached and os.path.getmtime(src) <= cache_mtime:
            colors[rel] = cached[rel]
            skipped += 1
            continue
        try:
            colors[rel] = average_color(src)
        except Exception as exc:  # noqa: BLE001 - report, fall back, continue
            # Not cached, so a transient failure heals itself on the next run and
            # a permanently unreadable image keeps being reported.
            colors[rel] = NEUTRAL
            failures.add(rel)
            print("  FAILED %s: %s (using %s)" % (rel, exc, NEUTRAL), file=sys.stderr)
            continue
        made += 1
        print("  %s  %s" % (rel, colors[rel]))

    # Rewrite only on a real change, so an unchanged run leaves the cache mtime
    # alone and the next run still skips everything.
    cacheable = {k: v for k, v in colors.items() if k not in failures}
    if cacheable != cached:
        save_cache(cacheable)

    stamped = sync_html(colors)

    print("tints: %d computed, %d cached, %d failed; %d data-tint in sync"
          % (made, skipped, len(failures), stamped))


if __name__ == "__main__":
    main()
