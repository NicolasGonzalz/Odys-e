"""Le même pan d'enceinte, avec la petite porte blindée à la place de la passerelle (voir mur_enceinte.py)."""
import importlib.util
from pathlib import Path

OUTLINE = False
CENTERED = False
VIEW = (1.0, 0.5, 0.35)


def build():
    spec = importlib.util.spec_from_file_location("mur_enceinte", Path(__file__).with_name("mur_enceinte.py"))
    wall = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(wall)
    return wall.build(catwalk=False)
