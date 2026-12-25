"""Le disque de la Grande Porte (P-07) et ses huit pênes : le client le fait tourner puis descendre (quest_props.gd)."""
import importlib.util
from pathlib import Path

OUTLINE = False
CENTERED = False
VIEW = (1.0, 0.45, 0.3)


def build():
    spec = importlib.util.spec_from_file_location("grande_porte", Path(__file__).with_name("grande_porte.py"))
    gate = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(gate)
    return gate.build_disc()
