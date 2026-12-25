"""Assemble le plan complet du monde : végétation, ville, ronces, lieux, marqueurs, apparition."""
import math
import random
from concurrent.futures import ProcessPoolExecutor
from itertools import repeat

from . import grand_bunker
from .arenas import dress_arenas
from .city import generate_buildings, outside_buildings
from .doorstep import off_doorsteps
from .drowned_lands import dress_drowned_lands
from .greenhouses import dress_greenhouses
from .level import on_level_ground
from .placement import LabeledActor, Placement, WorldPlan
from .roadside import scatter_roadsides
from .scatter import scatter_barrier, scatter_rule
from .snow_site import dress_snow_site
from .square import dress_square, squares
from .stilt_village import dress_stilt_village
from .streets import dress_streets

SEED = 2026
WORKERS = 6  # processus de calcul : assez pour aller vite sans saturer le PC

# Gabarit provisoire de chaque type de lieu : (largeur, profondeur, hauteur) en mètres,
# exprimé en multiples du rayon du lieu pour la largeur et la profondeur.
STRUCTURES = {
    "batiment": (1.1, 0.9, 12),
    "entree": (0.5, 0.5, 4),
    "pont": (1.2, 0.4, 1.5),
}

# Lieux dressés à la main, d'après leur sorte.
DRESSED = {"serres": dress_greenhouses, "pilotis": dress_stilt_village}


def build_plan(layout, terrain, catalog, rules, roadside=None, seed=SEED):
    plan = WorldPlan()
    buildings = generate_buildings(layout, terrain, seed)
    scattered = [*_scatter_all(rules, layout, terrain, catalog, seed), *dress_streets(layout, terrain, seed)]
    for placement in [*buildings, *on_level_ground(off_doorsteps(outside_buildings(scattered, buildings), layout), terrain)]:
        plan.add(placement)
    for placement in on_level_ground(off_doorsteps(scatter_roadsides(layout, terrain, catalog, roadside or {}, seed), layout), terrain):
        plan.add(placement)
    for place in layout.places:
        if place["kind"] in ("village", "batiment") and place["id"] not in BARE:
            for placement in _clutter(place, layout, terrain, seed):
                plan.add(placement)
    for place in squares(layout):
        for placement in dress_square(place, terrain):
            plan.add(placement)
    for place in layout.places:
        for placement in DRESSED[place["kind"]](place, terrain, seed) if place["kind"] in DRESSED else []:
            plan.add(placement)
    for placement in [*dress_arenas(layout, terrain, seed), *dress_snow_site(terrain, seed), *dress_drowned_lands(terrain, seed), *grand_bunker.placements()]:
        plan.add(placement)
    for barrier in layout.data["barriers"]:
        for placement in scatter_barrier(barrier, layout, terrain, catalog, seed):
            plan.add(placement)

    plan.labeled += _places(layout, terrain)
    plan.labeled += _markers(layout, terrain)
    plan.spawn = _spawn_point(layout, terrain)
    return plan


def _scatter_all(rules, layout, terrain, catalog, seed):
    """Toutes les règles de toutes les zones, en parallèle ; l'ordre reste celui du fichier."""
    jobs = [(region_id, rule) for region_id, region_rules in rules.items() for rule in region_rules]
    with ProcessPoolExecutor(WORKERS) as pool:
        for placements in pool.map(scatter_rule, *zip(*jobs), repeat(layout), repeat(terrain),
                                   repeat(catalog), repeat(seed)):
            yield from placements


# --- Lieux ------------------------------------------------------------------------------------

def _places(layout, terrain):
    labeled = []
    for place in layout.places:
        for index, placement in enumerate([*_structure(place, terrain), *_entrance(place, terrain)]):
            suffix = f" ({index + 1})" if index else ""
            labeled.append(LabeledActor(f"Lieu — {place['name']}{suffix}", "Odyssee/Lieux",
                                        placement, ["lieu", place["id"]]))
    return labeled


def _entrance(place, terrain):
    """La façade modélisée d'un lieu souterrain (« entrance »), devant lui."""
    if "entrance" not in place:
        return []
    x, y = place["entrance"]["pos"]
    return [Placement(place["entrance"]["model"], x, y, terrain.height(x, y), place.get("yaw_deg", 0.0))]


def _structure(place, terrain):
    """Forme provisoire d'un lieu selon son type."""
    x, y = place["pos"]
    radius = place["radius_m"]
    kind = place["kind"]
    if kind == "village":
        return _village(x, y, radius, terrain)
    if "model" in place:  # lieu modélisé d'un seul tenant (station-service…)
        return [Placement(place["model"], x, y, terrain.height(x, y), place.get("yaw_deg", 0.0))]
    if kind == "arbre_geant":
        return [Placement("arbre_geant", x, y, terrain.height(x, y), 0.0, (3.0, 3.0, 3.0))]
    if kind not in STRUCTURES:
        return []  # simple repère (ex. col du plateau) : pas de construction
    width, depth, height = STRUCTURES[kind]
    return [Placement("batiment", x, y, terrain.height(x, y), 0.0,
                      (width * radius * 2, depth * radius * 2, height))]


# Ce qu'on laisse derrière soi en partant vite : (élément, nombre, distance au centre en rayons).
CLUTTER = [("bidons", 3, (0.3, 0.9)), ("cloture", 4, (0.75, 1.0)), ("voiture_rouillee", 2, (0.2, 0.8)),
           ("lampadaire_casse", 2, (0.15, 0.5)), ("tronc_couche", 1, (0.6, 1.0))]


BARE = ("centre_stase", "centre_recrutement")  # meublés ailleurs : pas de désordre au hasard
MODEL_CLEAR_M = 16  # rayon laissé libre autour d'un lieu modélisé d'un seul tenant


def _clutter(place, layout, terrain, seed):
    """Traces de la vie d'avant autour d'un village ou d'un bâtiment (ferme, station-service…)."""
    x, y = place["pos"]
    radius = place["radius_m"]
    rng = random.Random(f"{seed}-{place['id']}")
    placements = []
    for element, count, (near, far) in CLUTTER:
        for _ in range(count):
            angle = rng.uniform(0, 2 * math.pi)
            distance = radius * rng.uniform(near, far)
            px, py = x + math.cos(angle) * distance, y + math.sin(angle) * distance
            on_road = layout.distance_to_paths(px, py) < 1.0
            # Sur la dalle d'un lieu modélisé (station-service), seules les voitures restent.
            on_model = "model" in place and distance < MODEL_CLEAR_M
            if element != "voiture_rouillee" and (on_road or on_model):
                continue
            if layout.distance_to_rails(px, py) < 2.5:
                continue  # rien sur le ballast
            if terrain.height(px, py) > 0.4:
                placements.append(Placement(element, px, py, terrain.height(px, py), rng.uniform(0, 360)))
    return placements


def _village(x, y, radius, terrain, houses=7):
    """Maisons autour d'une place irrégulière, tournées vers elle (un peu de travers) ; deux sont
    effondrées. Au milieu, le puits ; au bord de la place, une charrette abandonnée."""
    rng = random.Random(f"village-{x}-{y}")
    placements = []
    for index in range(houses):
        angle = 2 * math.pi * (index + rng.uniform(-0.2, 0.2)) / houses
        distance = radius * rng.uniform(0.32, 0.45)
        hx, hy = x + math.cos(angle) * distance, y + math.sin(angle) * distance
        yaw = math.degrees(angle) + 180 + rng.uniform(-15, 15)  # la porte (+x) regarde la place
        element = "maison_effondree" if index in (2, 5) else "maison"
        placements.append(Placement(element, hx, hy, terrain.height(hx, hy), yaw))
    wx, wy = x + rng.uniform(-3, 3), y + rng.uniform(-3, 3)
    placements.append(Placement("puits", wx, wy, terrain.height(wx, wy), rng.uniform(0, 360)))
    angle = rng.uniform(0, 2 * math.pi)
    cx, cy = x + math.cos(angle) * radius * 0.3, y + math.sin(angle) * radius * 0.3
    placements.append(Placement("charrette", cx, cy, terrain.height(cx, cy), rng.uniform(0, 360)))
    return placements


# --- Boss, artefacts, cocons ------------------------------------------------------------------

def _markers(layout, terrain):
    data = layout.data
    labeled = []
    for boss in (b for b in data["bosses"] if "pos" in b):  # celui de la mine est sous terre
        labeled.append(_marker("marqueur_boss", boss["pos"], f"Boss — {boss['name']}",
                               "Odyssee/Boss", ["boss", boss["id"]], terrain))
    for artifact in data["artifacts"]:
        labeled.append(_marker("marqueur_artefact", artifact["pos"],
                               f"Artefact — {artifact['name']}", "Odyssee/Artefacts",
                               ["artefact", artifact["id"]], terrain))
    for index, cocoon in enumerate(data["cocoons"], start=1):
        labeled.append(_marker("cocon", cocoon, f"Cocon {index:02d}", "Odyssee/Cocons",
                               ["cocon", f"cocon_{index:02d}"], terrain))
    return labeled


def _marker(element, pos, label, folder, tags, terrain):
    x, y = pos
    return LabeledActor(label, folder, Placement(element, x, y, terrain.height(x, y)), tags)


def _spawn_point(layout, terrain):
    """Les joueurs apparaissent devant le centre de stase."""
    start = next(p for p in layout.places if p.get("spawn"))
    x, y = start["pos"][0], start["pos"][1] + start["radius_m"] + 10
    return (x, y, terrain.height(x, y) + 2.0)
