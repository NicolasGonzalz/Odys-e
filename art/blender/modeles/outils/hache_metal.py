"""Hache en métal (niveau 2).

Référence : art/concepts/objets/outils-et-ressources.png (découpe : references/hache.png).
Debout (manche selon z), tranchant vers -x comme sur le concept. Hauteur 0,75 m. Manche épais et
régulier, un peu cambré, pied évasé verdi par l'usage ; deux bandages ; tête large au tranchant
bombé et ébréché, fil poli plus clair, taches de rouille.
"""
import math

from lowpoly.finish import outward_normals
from lowpoly.materials import flat_material
from lowpoly.organic import tube
from lowpoly.profile import profile_solid
from lowpoly.shading import two_tone
from lowpoly.shapes import cylinder
from lowpoly.tool_parts import (HAFT_FLATTEN, HAFT_SIDES, TOOL_COLORS, cloth_band, grip, material, rust_spots,
                                shade_wood, wood_details)

ICON = True
VIEW = (0.0, -1.0, 0.12)              # de face, comme le dessin
PREVIEW_ROTATION_DEG = (0, 24, 0)     # incliné comme sur le concept (aperçu seulement)

EYE_X, TOP = 0.02, 0.75               # axe du manche dans l'œil ; haut du manche
BUTT_TOP = 0.13                       # le pied verdi va jusque-là
BUTT = (0.36, 0.34, 0.24)
EDGE_BAND = 0.030                     # largeur du fil poli (m)

# Profil de la tête (x, z) : dessus presque droit, tranchant bombé avec une brèche, barbe douce,
# talon carré.
HEAD = [(0.078, 0.708), (0.078, 0.585), (0.055, 0.577), (-0.012, 0.582), (-0.06, 0.575), (-0.105, 0.553),
        (-0.145, 0.522), (-0.178, 0.503), (-0.194, 0.54), (-0.204, 0.582), (-0.195, 0.591), (-0.208, 0.603),
        (-0.21, 0.65), (-0.201, 0.702), (-0.183, 0.757), (-0.135, 0.74), (-0.08, 0.728), (-0.03, 0.721),
        (0.06, 0.72)]
# Épaisseur (x, épaisseur totale) : fil fin, joues qui se renflent, œil épais, talon un peu moins.
THICKNESS = [(-0.215, 0.003), (-0.178, 0.011), (-0.12, 0.018), (-0.06, 0.028), (-0.025, 0.048), (0.055, 0.048),
             (0.078, 0.042)]


def build():
    return [*_handle(), *cloth_band("bandage_haut", _center_x, _radius, 0.40, 0.545, seed=2),
            *grip("bandage_bas", _center_x, _radius, 0.12, 0.225, seed=1), _head(),
            *rust_spots("rouille", [(-0.125, 0.70, 0.013), (-0.15, 0.57, 0.014)], lambda x: _thickness(x) / 2 + 0.0015, seed=3), *_nicks()]


# --- Manche -------------------------------------------------------------------------------------

def _center_x(z):
    """Cambrure douce, et le pied qui revient vers l'avant."""
    kick = max(0.0, 1.0 - z / 0.22)
    return EYE_X + 0.012 * math.sin(math.pi * min(1.0, z / 0.6)) - 0.016 * kick * kick


def _radius(z):
    """Régulier sur toute la longueur ; seul le pied s'évase."""
    flare = max(0.0, 1.0 - z / 0.15)
    return 0.0245 + 0.007 * flare


def _handle():
    wood = _stretch("bois", [BUTT_TOP + (TOP - BUTT_TOP) * k / 7 for k in range(8)], material("bois"))
    butt = _stretch("embout", [0.0, 0.012, 0.05, 0.09, BUTT_TOP], flat_material("hache_embout", BUTT), first=0.9)
    outward_normals(butt)
    two_tone(butt, BUTT, tuple(c * 0.75 for c in BUTT), "hache_embout", spread=0.08, seed=2)
    return [shade_wood(wood, seed=1), butt,
            *wood_details("manche", _center_x, _radius, 0.24, 0.39, seed=1, sawn_end=False)]


def _stretch(name, heights, color, first=1.0):
    """Un tronçon du manche ; `first` resserre sa première tranche (arête du pied cassée)."""
    radii = [_radius(z) * (first if k == 0 else 1.0) for k, z in enumerate(heights)]
    return tube(f"manche_{name}", [(_center_x(z), 0.0, z) for z in heights], radii, color, sides=HAFT_SIDES,
                flatten=HAFT_FLATTEN)


# --- Tête ---------------------------------------------------------------------------------------

def _thickness(x):
    """Épaisseur de la tête à l'abscisse x, interpolée dans THICKNESS (en amande vue de dessus)."""
    for (x0, t0), (x1, t1) in zip(THICKNESS, THICKNESS[1:]):
        if x <= x1:
            u = max(0.0, (x - x0) / (x1 - x0))
            return t0 + (t1 - t0) * u
    return THICKNESS[-1][1]


def _head():
    """La tête : deux tons d'acier, puis le fil poli tout le long du tranchant."""
    edge_limit = min(x for x, _ in HEAD) + EDGE_BAND
    head = profile_solid("tete", HEAD, _thickness, [material("metal")], lambda _: 0,
                         cuts_x=sorted([x for x, _ in THICKNESS[2:-1]] + [edge_limit]), chamfer=0.003)
    two_tone(head, TOOL_COLORS["metal"], TOOL_COLORS["metal_sombre"], "hache_metal_tete", threshold=0.5,
             spread=0.08, seed=6)
    head.data.materials.append(material("metal_clair"))
    for polygon in head.data.polygons:
        if polygon.center.x < edge_limit:
            polygon.material_index = len(head.data.materials) - 1
    return head


def _nicks():
    """Coups et piqûres sombres sur les joues, comme sur le dessin."""
    dark, parts = material("metal_sombre"), []
    for i, (x, z, radius) in enumerate(((-0.15, 0.655, 0.006), (-0.128, 0.645, 0.004), (0.05, 0.69, 0.005))):
        for side in (-1, 1):
            parts.append(cylinder(f"piqure_{i}_{side}", radius, 0.0015, dark, vertices=6, rotation_deg=(90, 0, 0),
                                  location=(x, side * (_thickness(x) / 2 + 0.0008), z)))
    return parts
