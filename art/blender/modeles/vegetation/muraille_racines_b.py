"""Un second pan de la muraille de la zone 5, pour qu'elle ne se répète pas (voir muraille_racines.py)."""
import importlib.util
from pathlib import Path

CENTERED = False
OUTLINE = False
VIEW = (1.0, 0.5, 0.35)


def build():
    spec = importlib.util.spec_from_file_location("muraille_racines", Path(__file__).with_name("muraille_racines.py"))
    wall = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(wall)
    return wall.build(seed=64)
