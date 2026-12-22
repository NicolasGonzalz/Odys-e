"""Voiture abandonnée, peinture rouge délavé : le modèle de voiture_rouillee.py, autre couleur."""
import importlib.util
from pathlib import Path

COLOR = (0.56, 0.22, 0.17)


def build():
    path = Path(__file__).with_name("voiture_rouillee.py")
    spec = importlib.util.spec_from_file_location("voiture_base", path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module.build(COLOR)
