from __future__ import annotations

import os
import sys
from pathlib import Path

import PyInstaller.__main__

ROOT = Path(__file__).resolve().parent
ICON = ROOT / "assets" / "paltabyte.png"


def main() -> None:
    add_data = f"{ROOT / 'assets'}{os.pathsep}assets"
    args = [
        str(ROOT / "app.py"),
        "--name=PaltaPlanner",
        "--windowed",
        "--noconfirm",
        "--clean",
        f"--add-data={add_data}",
        f"--paths={ROOT}",
    ]

    # PNG works as an icon on many Linux desktop environments. Windows builds
    # look best with an .ico and macOS builds with an .icns, so users may add
    # those formats later without changing the application code.
    if ICON.exists() and sys.platform.startswith("linux"):
        args.append(f"--icon={ICON}")

    PyInstaller.__main__.run(args)


if __name__ == "__main__":
    main()
