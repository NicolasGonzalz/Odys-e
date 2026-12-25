"""Deuxième voiture noyée, couchée sur l'autre flanc et bleu passé (voir epave_noyee.py)."""
import importlib.util
from pathlib import Path

CENTERED = False
OUTLINE = False


def build():
    spec = importlib.util.spec_from_file_location("epave_noyee", Path(__file__).with_name("epave_noyee.py"))
    first = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(first)
    return first.build(paint=(0.30, 0.38, 0.40), tilt=(-11, -6, 0), seed=9)
