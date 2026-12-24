# /// script
# requires-python = ">=3.13"
# dependencies = ["pillow>=11"]
# ///
"""Generate the desktop app icons and the web favicon from the SVGs in `desktop/icon-source`.

Usage, from the repository root (needs `npm install` in the desktop folder):

    uv run scripts/build_icons.py

`tauri icon` draws every size from a single image, but the circuit lines of the full icon blur
when they are small. So the small sizes come from a simplified drawing, and `icon.ico` is put
together here with both.
"""

import io
import shutil
import struct
import subprocess
import sys
import tempfile
from pathlib import Path

from PIL import Image

DESKTOP = Path(__file__).resolve().parent.parent / "apps/studytron_3000/desktop"
SOURCE = DESKTOP / "icon-source"
ICONS = DESKTOP / "src-tauri/icons"
FAVICON = DESKTOP.parent / "client/public/favicon.svg"

# Tauri uses the first layer as the window icon in dev, and recommends 32px for it.
SMALL_SIZES = [32, 16, 24, 48]
LARGE_SIZES = [64, 256]


def tauri_icon(svg: Path, out: Path, sizes: list[int] | None = None) -> None:
    # On Windows `npx` is a `.cmd` file, which only runs through its full path.
    npx = shutil.which("npx")
    if npx is None:
        sys.exit("'npx' not found. Install Node.js before building the icons.")

    command = [npx, "tauri", "icon", str(svg), "-o", str(out)]
    if sizes:
        command += ["-p", ",".join(map(str, sizes))]
    subprocess.run(command, cwd=DESKTOP, check=True, stdout=subprocess.DEVNULL)


def ico_layer(png: Path) -> tuple[int, bytes]:
    """Return the size and the encoded image of one layer."""
    with Image.open(png) as image:
        size = image.width
        buffer = io.BytesIO()
        # Only the 256px layer may be PNG in the original ICO format; the others are bitmaps.
        image.convert("RGBA").save(
            buffer,
            format="ICO",
            sizes=[(size, size)],
            bitmap_format="png" if size == 256 else "bmp",
        )
    # Drop the header (6 bytes) and the single directory entry (16 bytes) Pillow wrote.
    return size, buffer.getvalue()[22:]


def write_ico(pngs: list[Path], target: Path) -> None:
    """Write the layers in the given order (Pillow alone would sort them by size)."""
    layers = [ico_layer(png) for png in pngs]
    offset = 6 + 16 * len(layers)
    directory = struct.pack("<HHH", 0, 1, len(layers))
    for size, data in layers:
        # 256 does not fit in one byte, so the format stores it as 0.
        side = size % 256
        directory += struct.pack(
            "<BBBBHHII", side, side, 0, 0, 1, 32, len(data), offset
        )
        offset += len(data)
    target.write_bytes(directory + b"".join(data for _, data in layers))


def main() -> None:
    with tempfile.TemporaryDirectory() as temp:
        full, small, large = (Path(temp) / name for name in ("full", "small", "large"))
        tauri_icon(SOURCE / "icon.svg", full)
        tauri_icon(SOURCE / "icon.svg", large, LARGE_SIZES)
        tauri_icon(SOURCE / "icon-small.svg", small, SMALL_SIZES)

        # `tauri icon` also creates mobile icons and extra sizes: update only what we ship.
        for icon in ICONS.iterdir():
            if (full / icon.name).is_file():
                shutil.copyfile(full / icon.name, icon)
        shutil.copyfile(small / "32x32.png", ICONS / "32x32.png")

        write_ico(
            [small / f"{size}x{size}.png" for size in SMALL_SIZES]
            + [large / f"{size}x{size}.png" for size in LARGE_SIZES],
            ICONS / "icon.ico",
        )

    # Browser tabs show the favicon at 16-32px, so it uses the simplified drawing.
    shutil.copyfile(SOURCE / "icon-small.svg", FAVICON)
    print(f"Icons written to {ICONS} and {FAVICON}")


if __name__ == "__main__":
    main()
