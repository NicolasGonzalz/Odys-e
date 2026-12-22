#!/usr/bin/env python3
"""Copie les modèles, palettes et icônes de art/exports dans godot/assets (ADR 0005).

Godot ne lit que les fichiers de son projet : on y recopie les exports de Blender, sans les
versionner une seconde fois (godot/assets est ignoré par Git). À relancer après une
reconstruction dans Blender ; seuls les fichiers modifiés sont recopiés.

    scripts/godot_assets.py          # copie
    scripts/godot_assets.py --check  # liste ce qui manque ou a changé, sans rien copier
"""

import argparse
import filecmp
import shutil
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SOURCE = ROOT / "art" / "exports"
TARGET = ROOT / "godot" / "assets"
SUFFIXES = {".fbx", ".png", ".glb", ".gltf"}


def stale_files() -> list[Path]:
    """Les fichiers de art/exports absents de godot/assets ou différents."""
    stale = []
    for source in sorted(SOURCE.rglob("*")):
        if source.suffix.lower() not in SUFFIXES or not source.is_file():
            continue
        target = TARGET / source.relative_to(SOURCE)
        if not target.exists() or not filecmp.cmp(source, target, shallow=False):
            stale.append(source)
    return stale


def copy(files: list[Path]) -> None:
    for source in files:
        target = TARGET / source.relative_to(SOURCE)
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(source, target)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--check", action="store_true", help="ne rien copier")
    args = parser.parse_args()
    stale = stale_files()
    if args.check:
        for source in stale:
            print(source.relative_to(SOURCE))
        return 1 if stale else 0
    copy(stale)
    print(f"{len(stale)} fichier(s) copié(s) dans {TARGET.relative_to(ROOT)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
