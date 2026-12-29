#!/usr/bin/env python3
"""Icônes du HUD (art/ui/icone_*.png) : vie, faim, soif, endurance, en polygones nets à facettes,
blanches (le client Godot les teinte). Le reste de l'interface est dessiné par le jeu
(godot/scripts/ui/).

Relancer ce script redonne les mêmes images ; ensuite scripts/godot_assets.py les recopie.

Usage (depuis la racine du dépôt) : python3 tools/ui/generate_ui_art.py
"""
from pathlib import Path

from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "art" / "ui"
SUPERSAMPLE = 4  # dessin en grand puis réduction : bords nets mais lissés


# --- Icônes (blanches : teintées par l'interface) ---------------------------------------------

ICONS = {  # polygones dans un carré de 64, facettes en niveaux de gris
    # (icone_soif.png, une goutte, est dessinée à la main : le script ne la génère pas)
    "icone_sante": [[(32, 58), (6, 30), (6, 16), (16, 8), (32, 18)],
                    [(32, 58), (58, 30), (58, 16), (48, 8), (32, 18)]],
    "icone_endurance": [[(38, 4), (14, 36), (30, 36), (24, 60)], [(24, 60), (50, 26), (34, 26), (38, 4)]],
    "icone_faim": [[(30, 6), (50, 8), (60, 24), (40, 24)],
                   [(30, 6), (40, 24), (60, 24), (54, 40), (38, 44), (24, 34), (22, 18)],
                   [(26, 36), (34, 42), (18, 56), (12, 50)],
                   [(6, 48), (14, 46), (18, 54), (16, 62), (8, 60), (4, 54)]],
}
FACET_GRAYS = [255, 222]


def icon(polygons, size=64):
    s = SUPERSAMPLE
    image = Image.new("RGBA", (size * s, size * s), (0, 0, 0, 0))
    draw = ImageDraw.Draw(image)
    for index, polygon in enumerate(polygons):
        gray = FACET_GRAYS[index % len(FACET_GRAYS)]
        draw.polygon([(x * s, y * s) for x, y in polygon], fill=(gray, gray, gray, 255))
    return image.resize((size, size), Image.LANCZOS)


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    for name, polygons in ICONS.items():
        icon(polygons).save(OUT / f"{name}.png")
    print(f"Icônes du HUD : {len(ICONS)} images dans {OUT}")


if __name__ == "__main__":
    main()
