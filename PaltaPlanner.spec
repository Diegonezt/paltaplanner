# -*- mode: python ; coding: utf-8 -*-
"""PyInstaller spec for PaltaPlanner.

Build from the project root (after tools/create_icons.py has produced the
.ico/.icns files, needed on Windows/macOS):

    pyinstaller --noconfirm --clean PaltaPlanner.spec

This produces a onedir build in dist/PaltaPlanner (dist/PaltaPlanner.app on
macOS). onedir is easier to debug than onefile and starts faster; the
installer scripts (Inno Setup / AppImage / DMG) package that folder.
"""

from pathlib import Path
import sys

# This file is meant to be invoked from the project root via `pyinstaller
# PaltaPlanner.spec`, so the working directory is the project root.
ROOT = Path.cwd()
ASSETS = ROOT / "assets"

APP_NAME = "PaltaPlanner"
APP_VERSION = "0.3.0"

icon = None
if sys.platform == "win32":
    icon = str(ASSETS / "paltaplanner.ico")
elif sys.platform == "darwin":
    icon = str(ASSETS / "paltaplanner.icns")

analysis = Analysis(
    [str(ROOT / "app.py")],
    pathex=[str(ROOT)],
    binaries=[],
    datas=[
        (str(ASSETS), "assets"),
    ],
    hiddenimports=[],
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=[],
    noarchive=False,
    optimize=0,
)

python_archive = PYZ(analysis.pure)

executable = EXE(
    python_archive,
    analysis.scripts,
    [],
    exclude_binaries=True,
    name=APP_NAME,
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=False,
    console=False,
    icon=icon,
)

application_folder = COLLECT(
    executable,
    analysis.binaries,
    analysis.datas,
    strip=False,
    upx=False,
    name=APP_NAME,
)

if sys.platform == "darwin":
    mac_application = BUNDLE(
        application_folder,
        name=f"{APP_NAME}.app",
        icon=icon,
        bundle_identifier="cl.paltaplanner.desktop",
        info_plist={
            "CFBundleName": APP_NAME,
            "CFBundleDisplayName": APP_NAME,
            "CFBundleShortVersionString": APP_VERSION,
            "CFBundleVersion": APP_VERSION,
            "NSHighResolutionCapable": True,
        },
    )
