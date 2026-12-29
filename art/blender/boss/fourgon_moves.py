"""Les mouvements du fourgon U-12 (docs/BOSS.md) : durées et instants. Il n'a pas de squelette : c'est le jeu qui fait bouger ses
pièces (godot/scripts/boss/truck_body.gd). Le serveur suit la même fiche (server/src/boss/sheets/Fourgon.cpp).

    python3 art/blender/boss/fourgon_moves.py     # écrit art/exports/boss/fourgon.json
"""
import json
from pathlib import Path

EXPORT = Path(__file__).resolve().parents[2] / "exports" / "boss" / "fourgon.json"

# nom -> (secondes, en boucle, m/s au sol, événements)
MOVES = {
    "eteint": (4.0, True, 0.0, {}),
    "reveil": (4.0, False, 0.0, {"allume": 0.4, "moteur": 1.2, "klaxonne": 2.6}),
    "repos": (4.0, True, 0.0, {}),
    "roule": (2.0, True, 4.0, {}),
    "ouvre_debut": (1.4, False, 0.0, {"cale": 0.1, "capot": 0.7}),
    "ouvert": (2.0, True, 0.0, {"vapeur": [0.0, 1.0]}),
    "ouvre_fin": (1.2, False, 0.0, {"ferme": 0.3, "moteur": 0.5}),
    "touche": (0.9, False, 0.0, {"tole": 0.05}),
    "mort": (6.0, False, 0.0, {"tole": 0.1, "explose": 1.2, "s_effondre": 3.0, "s_eteint": 4.0}),
    "canon": (5.0, False, 0.0, {"vise": 0.2, "eau_debut": 1.3, "eau_fin": 4.2}),
    "derapage": (2.6, False, 0.0, {"accelere": 0.1, "derape": 0.7}),
    "racines": (3.4, False, 0.0, {"leve": 0.3, "impact": 1.4}),
    "charge_elan": (1.7, False, 0.0, {"accelere": 0.05, "phares": 0.2}),
    "charge": (1.0, True, 12.0, {}),
    "charge_choc": (1.9, False, 0.0, {"choc": 0.05}),
    "sirene": (4.0, False, 0.0, {"vise": 0.2, "sirene": 1.3, "onde": [1.3, 2.3]}),
}


def write_sheet():
    sheet = {name: {"seconds": seconds, "loop": loop, "speed": speed, "events": events} for name, (seconds, loop, speed, events) in MOVES.items()}
    EXPORT.write_text(json.dumps(sheet, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")


if __name__ == "__main__":
    write_sheet()
