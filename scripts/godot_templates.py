#!/usr/bin/env python3
"""Installe seulement les modèles d'export Godot utiles (Linux et Windows, version finale).

L'archive officielle des modèles pèse plus d'un gigaoctet (toutes les plateformes) : on la lit à
distance, par plages HTTP, et on n'en extrait que les fichiers demandés (~150 Mo au total). Ils
vont là où Godot les cherche : ~/.local/share/godot/export_templates/<version>/ (Linux).

    scripts/godot_templates.py            # Godot 4.8, Linux + Windows
    scripts/godot_templates.py --debug    # ajoute les modèles de debug
"""

import argparse
import io
import sys
import urllib.request
import zipfile
from pathlib import Path

VERSION = "4.8"
URL = (f"https://github.com/godotengine/godot/releases/download/{VERSION}-stable/"
       f"Godot_v{VERSION}-stable_export_templates.tpz")
RELEASE = ["linux_release.x86_64", "windows_release_x86_64.exe"]
DEBUG = ["linux_debug.x86_64", "windows_debug_x86_64.exe"]


class RemoteFile(io.RawIOBase):
    """Un fichier distant lisible et déplaçable (seek), lu par plages HTTP à la demande."""

    def __init__(self, url: str):
        super().__init__()
        request = urllib.request.Request(url, method="HEAD")
        with urllib.request.urlopen(request) as response:
            self._url = response.url  # après les redirections
            self._size = int(response.headers["Content-Length"])
        self._position = 0

    def readable(self) -> bool:
        return True

    def seekable(self) -> bool:
        return True

    def tell(self) -> int:
        return self._position

    def seek(self, offset: int, whence: int = io.SEEK_SET) -> int:
        base = {io.SEEK_SET: 0, io.SEEK_CUR: self._position, io.SEEK_END: self._size}[whence]
        self._position = base + offset
        return self._position

    def readinto(self, buffer) -> int:
        end = min(self._position + len(buffer), self._size) - 1
        if end < self._position:
            return 0
        request = urllib.request.Request(self._url,
                                         headers={"Range": f"bytes={self._position}-{end}"})
        with urllib.request.urlopen(request) as response:
            data = response.read()
        buffer[:len(data)] = data
        self._position += len(data)
        return len(data)


def install(names: list[str], target: Path) -> None:
    target.mkdir(parents=True, exist_ok=True)
    remote = io.BufferedReader(RemoteFile(URL), buffer_size=1 << 20)
    with zipfile.ZipFile(remote) as archive:
        for name in names:
            destination = target / name
            if destination.exists():
                print(f"déjà là : {name}")
                continue
            member = f"templates/{name}"
            with archive.open(member) as source, open(destination, "wb") as output:
                while chunk := source.read(1 << 20):
                    output.write(chunk)
            destination.chmod(0o755)
            print(f"installé : {name} ({destination.stat().st_size // (1 << 20)} Mo)")
    (target / "version.txt").write_text(f"{VERSION}.stable\n")


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--debug", action="store_true", help="modèles de debug en plus")
    parser.add_argument("--target", type=Path,
                        default=Path.home() / ".local/share/godot/export_templates"
                        / f"{VERSION}.stable")
    args = parser.parse_args()
    install(RELEASE + (DEBUG if args.debug else []), args.target)
    return 0


if __name__ == "__main__":
    sys.exit(main())
