"""Accès au plan du bunker, partagé avec tools/worldgen (dimensions, passages, meubles, lampes)."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[4] / "tools" / "worldgen"))

from odyssee_world import grand_bunker as plan  # noqa: E402,F401
