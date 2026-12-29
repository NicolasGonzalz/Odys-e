#!/usr/bin/env python3
"""Vérifie qu'un joueur peut aller à pied partout où le jeu l'attend, avec la pente maximale de la simulation.

Part du centre de stase et remplit la carte de proche en proche, case par case (1 m) : une case se monte si
sa pente est sous la limite (shared/src/sim : au-delà, on glisse). Les murs et le décor ne sont pas comptés.

    python3 tools/worldgen/check_access.py          # liste chaque lieu, boss et grotte
"""
import json
import math
from collections import deque
from pathlib import Path

import numpy as np
from PIL import Image

HERE = Path(__file__).resolve().parent
MAX_SLOPE = 1.0  # montée par mètre (45 degrés), corrigée par main() si on la change
NEAR_M = 12      # un lieu est accessible si une case atteinte est à cette distance


def heights():
    raw = np.asarray(Image.open(HERE / "output" / "heightmap.png")).astype(np.float32)
    return (raw - 32768) / 64


def reachable(ground, start, max_slope):
    """Cases atteintes depuis `start` (x, y) sans jamais monter plus raide que `max_slope`."""
    rows, cols = ground.shape
    reached = np.zeros(ground.shape, dtype=bool)
    reached[start[1], start[0]] = True
    queue = deque([start])
    steps = [(dx, dy, math.hypot(dx, dy) * max_slope) for dx in (-1, 0, 1) for dy in (-1, 0, 1) if dx or dy]
    heights_list = ground.tolist()
    seen = bytearray(rows * cols)
    seen[start[1] * cols + start[0]] = 1
    while queue:
        x, y = queue.popleft()
        here = heights_list[y][x]
        for dx, dy, climb in steps:
            nx, ny = x + dx, y + dy
            if 0 <= nx < cols and 0 <= ny < rows and not seen[ny * cols + nx] and heights_list[ny][nx] - here <= climb:
                seen[ny * cols + nx] = 1
                queue.append((nx, ny))
    return np.frombuffer(bytes(seen), dtype=np.uint8).reshape(rows, cols).astype(bool)


def goals(layout):
    for kind in ("places", "bosses", "caves", "artifacts"):
        for goal in (g for g in layout[kind] if "pos" in g):  # le Foreur est dans sa grotte, déjà listée
            yield kind, goal["id"], goal["pos"]


def main(max_slope=MAX_SLOPE):
    layout = json.loads((HERE / "world_layout.json").read_text(encoding="utf-8"))
    ground = heights()
    start = next(p for p in layout["places"] if p.get("spawn"))["entrance"]["pos"]
    reached = reachable(ground, (int(start[0]), int(start[1]) - 12), max_slope)
    print(f"{100 * reached.mean():.0f} % de la carte atteinte à pied (montée maximale {max_slope:.2f} m par mètre)")
    for kind, name, (x, y) in goals(layout):
        window = reached[int(y) - NEAR_M:int(y) + NEAR_M + 1, int(x) - NEAR_M:int(x) + NEAR_M + 1]
        print(f"  {'ok      ' if window.any() else 'BLOQUÉ  '} {kind:10} {name}")
    return reached


if __name__ == "__main__":
    main()
