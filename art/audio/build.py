#!/usr/bin/env python3
"""Fabrique les sons du jeu : art/audio/sources + recettes -> art/exports/audio/<famille>/<nom>_<n>.ogg.

    python3 art/audio/build.py              # tout
    python3 art/audio/build.py hache_bois   # ces sons seulement

Demande numpy et ffmpeg. Ensuite : scripts/godot_assets.py, puis `godot --headless --path godot --import`.
"""
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from atelier.dsp import RATE, fade, level, write  # noqa: E402
from recettes import ambiances, arenes, armes, betes, ciel, interface, monstres, pas, recolte, robot, survie, trame  # noqa: E402

TARGET = Path(__file__).resolve().parent.parent / "exports" / "audio"
FAMILIES = {"pas": pas, "recolte": recolte, "interface": interface, "ambiances": ambiances, "robot": robot, "survie": survie,
            "armes": armes, "betes": betes, "ciel": ciel, "monstres": monstres, "arenes": arenes, "trame": trame}
WORKERS = 4


def build(family, name, variant):
    recipe, _count, db = FAMILIES[family].SOUNDS[name]
    sound = level(recipe(variant), db)
    if family != "ambiances" and name not in robot.LOOPS | ciel.LOOPS | monstres.LOOPS:  # une boucle se raccorde à elle-même, sans fondu
        sound = fade(sound)
    write(sound, TARGET / family / f"{name}_{variant + 1}.ogg")
    return f"{family}/{name}_{variant + 1}  {len(sound) / RATE:.2f} s"


def main():
    wanted = sys.argv[1:]
    jobs = [(family, name, k) for family, module in FAMILIES.items()
            for name, (_recipe, count, _db) in module.SOUNDS.items() for k in range(count)
            if not wanted or name in wanted]
    with ProcessPoolExecutor(WORKERS) as pool:
        for line in pool.map(build, *zip(*jobs)):
            print(line)


if __name__ == "__main__":
    main()
