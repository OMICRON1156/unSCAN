"""Generate macOS multi-resolution .icns icon from assets/app_icon.png."""

from __future__ import annotations

import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
SRC_PNG = ROOT / "assets" / "app_icon.png"
OUT_ICNS = ROOT / "packaging" / "macos" / "unSCAN.icns"

ICONSET_ENTRIES = [
    ("icon_16x16.png", 16),
    ("icon_16x16@2x.png", 32),
    ("icon_32x32.png", 32),
    ("icon_32x32@2x.png", 64),
    ("icon_128x128.png", 128),
    ("icon_128x128@2x.png", 256),
    ("icon_256x256.png", 256),
    ("icon_256x256@2x.png", 512),
    ("icon_512x512.png", 512),
    ("icon_512x512@2x.png", 1024),
]


def main() -> None:
    if not SRC_PNG.is_file():
        raise FileNotFoundError(f"Source icon not found: {SRC_PNG}")
    OUT_ICNS.parent.mkdir(parents=True, exist_ok=True)
    base = Image.open(SRC_PNG).convert("RGBA")

    if sys.platform == "darwin" and shutil.which("iconutil"):
        with tempfile.TemporaryDirectory() as tmp:
            iconset = Path(tmp) / "unSCAN.iconset"
            iconset.mkdir()
            for fname, size in ICONSET_ENTRIES:
                resized = base.resize((size, size), Image.Resampling.LANCZOS)
                resized.save(iconset / fname, format="PNG")
            subprocess.run(
                ["iconutil", "-c", "icns", str(iconset), "-o", str(OUT_ICNS)],
                check=True,
            )
    else:
        base.save(
            OUT_ICNS,
            format="ICNS",
            sizes=[(16, 16), (32, 32), (64, 64), (128, 128), (256, 256), (512, 512)],
        )

    print(f"Generated {OUT_ICNS} ({OUT_ICNS.stat().st_size} bytes)")


if __name__ == "__main__":
    main()
