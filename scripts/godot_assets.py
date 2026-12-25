#!/usr/bin/env python3
"""Copie les modèles, palettes, sons et icônes de art/exports (et les icônes du HUD de art/ui) dans godot/assets (ADR 0005).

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
TARGET = ROOT / "godot" / "assets"
# (dossier source, sous-dossier de godot/assets, motif des fichiers)
SOURCES = [
    (ROOT / "art" / "exports", TARGET, "*"),
    (ROOT / "art" / "ui", TARGET / "ui", "icone_*.png"),  # vie, faim, soif, endurance
    (ROOT / "art" / "ui", TARGET / "ui", "menu_*.jpg"),  # fonds du menu principal
]
SUFFIXES = {".fbx", ".png", ".jpg", ".glb", ".gltf", ".ogg", ".json"}


def stale_files() -> list[tuple[Path, Path]]:
    """Les (source, copie) absentes de godot/assets ou différentes."""
    stale = []
    for folder, target_folder, pattern in SOURCES:
        for source in sorted(folder.rglob(pattern)):
            if source.suffix.lower() not in SUFFIXES or not source.is_file():
                continue
            target = target_folder / source.relative_to(folder)
            if not target.exists() or not filecmp.cmp(source, target, shallow=False):
                stale.append((source, target))
    return stale


def copy(files: list[tuple[Path, Path]]) -> None:
    for source, target in files:
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(source, target)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--check", action="store_true", help="ne rien copier")
    args = parser.parse_args()
    stale = stale_files()
    if args.check:
        for source, _target in stale:
            print(source.relative_to(ROOT))
        return 1 if stale else 0
    copy(stale)
    print(f"{len(stale)} fichier(s) copié(s) dans {TARGET.relative_to(ROOT)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
