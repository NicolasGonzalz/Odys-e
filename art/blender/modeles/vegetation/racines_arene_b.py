"""Deuxième pan du cercle de racines de la Mère des marais, plus haut et plus ouvert (voir racines_arene.py)."""
import importlib.util
from pathlib import Path

CENTERED = False
OUTLINE = False
VIEW = (1.0, 0.5, 0.35)
ARCHES = [(3.8, -2.6, 8.2, 0.9, 0.70), (-3.8, 0.8, 5.2, -0.7, 0.58), (-1.6, 3.9, 6.0, 0.4, 0.52), (1.6, -3.8, 3.0, -0.9, 0.46), (-3.6, 2.4, 1.9, 0.6, 0.44)]


def build():
    spec = importlib.util.spec_from_file_location("racines_arene", Path(__file__).with_name("racines_arene.py"))
    first = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(first)
    return first.build(seed=34, arches=ARCHES, horn=-1)
