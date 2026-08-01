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


def resource_path(*parts: str) -> Path:
    """Path to a bundled resource (e.g. assets), read-only.

    When running from source, resources live next to the project folder.
    When running from a PyInstaller build, PyInstaller extracts bundled
    data either next to the executable (onedir) or into a temporary
    folder pointed to by ``sys._MEIPASS`` (onefile); both cases are
    reported through ``sys.frozen`` / ``sys._MEIPASS``. Without this
    check, a packaged build would look for assets next to the extracted
    config.py instead of next to the executable and fail to find the logo.
    """
    if getattr(sys, "frozen", False) and hasattr(sys, "_MEIPASS"):
        root = Path(sys._MEIPASS)
    else:
        root = PROJECT_DIR
    return root.joinpath(*parts)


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
    png = resource_path("assets", "paltabyte.png")
    if png.exists():
        return png
    return resource_path("assets", "paltaplanner.svg")
