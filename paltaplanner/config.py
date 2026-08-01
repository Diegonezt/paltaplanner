from __future__ import annotations

import os
import shutil
import sys
from pathlib import Path

APP_NAME = "PaltaPlanner"
APP_ID = "cl.paltaplanner.desktop"
APP_VERSION = "0.3.0"

PACKAGE_DIR = Path(__file__).resolve().parent
PROJECT_DIR = PACKAGE_DIR.parent
ASSETS_DIR = PROJECT_DIR / "assets"


def _default_data_dir() -> Path:
    """Return a platform-appropriate writable folder for app data."""
    if os.name == "nt":
        root = Path(os.getenv("LOCALAPPDATA", Path.home() / "AppData" / "Local"))
        return root / "PaltaPlanner"

    if sys.platform == "darwin":
        return Path.home() / "Library" / "Application Support" / "PaltaPlanner"

    xdg_data_home = os.getenv("XDG_DATA_HOME")
    root = Path(xdg_data_home) if xdg_data_home else Path.home() / ".local" / "share"
    return root / "paltaplanner"


DATA_DIR = _default_data_dir()
DATABASE_PATH = DATA_DIR / "paltaplanner.db"

# Old names used by earlier prototypes. The database migrates automatically
# only when the new location does not exist yet.
LEGACY_DATABASES = [
    Path.home() / ".local" / "share" / "organizaxp" / "organizaxp.db",
    Path.home() / ".local" / "share" / "paltaplanner" / "organiza_xp.db",
]


def ensure_data_dir() -> None:
    DATA_DIR.mkdir(parents=True, exist_ok=True)


def migrate_legacy_database() -> None:
    ensure_data_dir()
    if DATABASE_PATH.exists():
        return

    for old_path in LEGACY_DATABASES:
        if old_path.exists() and old_path.is_file():
            shutil.copy2(old_path, DATABASE_PATH)
            return


def logo_path() -> Path:
    """Prefer the user's paltabyte.png, with a built-in SVG fallback."""
    png = ASSETS_DIR / "paltabyte.png"
    return png if png.exists() else ASSETS_DIR / "paltaplanner.svg"
