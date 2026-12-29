#!/usr/bin/env python3
"""Assemble le jeu à distribuer (client Godot + serveur du solo + données + carte).

    scripts/package_client.py linux   --server build-release/server/odyssee_server
    scripts/package_client.py windows --server odyssee_server.exe --out odyssee-windows

Avant : l'extension compilée en version finale dans godot/bin/
(libodyssee.<plateforme>.template_release.x86_64.*), les modèles d'export installés
(scripts/godot_templates.py) et Godot dans le PATH (ou --godot). La carte et art/exports doivent
être là (Git LFS).

Le dossier produit :
    odyssee(.exe), odyssee.pck, libodyssee…  le jeu (export Godot)
    odyssee_server(.exe)                     le serveur, lancé par le jeu en solo
    data/                                    objets, recettes, ressources, histoire
    world/odyssee.world, colormap.png, decor.bin  la carte, ses couleurs et son décor
"""

import argparse
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PRESETS = {"linux": ("Linux", "odyssee.x86_64", "odyssee_server"),
           "windows": ("Windows", "odyssee.exe", "odyssee_server.exe")}


def run(command: list[str]) -> None:
    print("+", " ".join(command), flush=True)
    subprocess.run(command, check=True)


def export(godot: str, preset: str, executable: Path) -> None:
    run([sys.executable, str(ROOT / "scripts" / "godot_assets.py")])
    # Première ouverture : Godot importe les ressources (modèles, icônes) avant d'exporter.
    run([godot, "--headless", "--path", str(ROOT / "godot"), "--import"])
    run([godot, "--headless", "--path", str(ROOT / "godot"), "--export-release", preset,
         str(executable)])


def add_game_files(out: Path, server: Path, server_name: str) -> None:
    shutil.copy2(server, out / server_name)
    shutil.copytree(ROOT / "data", out / "data", dirs_exist_ok=True)
    world = out / "world"
    world.mkdir(exist_ok=True)
    for name in ("odyssee.world", "colormap.png", "decor.bin"):
        shutil.copy2(ROOT / "tools" / "worldgen" / "output" / name, world / name)
    shutil.copy2(ROOT / "packaging" / "LISEZMOI.txt", out / "LISEZMOI.txt")


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("platform", choices=sorted(PRESETS))
    parser.add_argument("--server", type=Path, required=True, help="serveur compilé pour la plateforme")
    parser.add_argument("--godot", default="godot", help="exécutable de Godot 4.8")
    parser.add_argument("--out", type=Path, help="dossier produit (défaut : build-export/<plateforme>)")
    args = parser.parse_args()
    preset, executable, server_name = PRESETS[args.platform]
    out = (args.out or ROOT / "build-export" / args.platform).resolve()
    out.mkdir(parents=True, exist_ok=True)
    export(args.godot, preset, out / executable)
    add_game_files(out, args.server.resolve(), server_name)
    print(f"Jeu assemblé dans {out}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
