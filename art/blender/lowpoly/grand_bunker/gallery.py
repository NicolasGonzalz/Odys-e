"""La galerie qui mène en zone 5 : du béton à la terre, un escalier taillé dans les racines, une bouche au pied de la montagne."""
import math
import random

from mathutils import Vector

from ..materials import flat_material
from ..quads import UP, Quads
from ..shapes import blob
from .colors import palette
from .growth import ivy, root, shelf_fungus, toadstool
from .plan import plan
from .shell import AXES, throat

RING_M = 2.0
SIDES = 9                      # facettes de la voûte
BULGE = 0.5                    # la paroi visible est derrière celle qui arrête : de la place pour la bosseler


def gallery_parts():
    rng, quads, colors = random.Random(52), Quads(), palette()
    colors["earth"] = [flat_material(f"gb_terre_{k}", tone) for k, tone in enumerate(((0.30, 0.25, 0.20), (0.27, 0.23, 0.19), (0.33, 0.28, 0.22)))]
    colors["trodden"] = flat_material("gb_terre_battue", (0.37, 0.31, 0.24))
    quads.box((sum(plan.GALLERY_X) / 2, 11, plan.MOUTH_Z - plan.FOOT + 0.1), AXES, (4, 4, 0.2), colors["dark"])
    throat(quads, colors, plan.PARTS["grand_bunker_galerie"].throats[0], rng)
    _vault(quads, colors, rng)
    _steps(quads, colors, rng)
    return [quads.build("galerie"), *_roots(colors, rng), *_glows(colors, rng), *_mouth(colors, rng)]


def floor_at(x):
    """La hauteur du sol, pente comprise (le milieu des marches)."""
    a, b = plan.GALLERY_X
    return 0.0 if x <= a else max(plan.MOUTH_Z, -(x - a) * plan.STEP / plan.GALLERY_RUN)


def _rings(rng):
    """Les anneaux de la voûte, d'un bout à l'autre : [[points du mur sud au mur nord]]."""
    (y0, y1), high = plan.GALLERY_Y, plan.GALLERY_H
    a, b = plan.GALLERY_X[0], plan.MOUTH_X[1] - 0.4
    count = round((b - a) / RING_M)
    rings = []
    for k in range(count + 1):
        x = a + (b - a) * k / count
        edge, ring = 0.05 if k in (0, count) else BULGE, []
        for j in range(SIDES + 1):
            turn = math.pi * j / SIDES
            out = 0.08 + rng.uniform(0, edge)
            y = (y0 + y1) / 2 - math.copysign(abs(math.cos(turn)) ** 0.45, math.cos(turn)) * ((y1 - y0) / 2 + out)
            ring.append(Vector((x, y, floor_at(x) - 0.3 + (high + 0.5 + out) * math.sin(turn) ** 0.6 if 0 < j < SIDES else floor_at(x) - 0.4)))
        rings.append(ring)
    return rings


def _vault(quads, colors, rng):
    rings = _rings(rng)
    for k, (near, far) in enumerate(zip(rings, rings[1:])):
        axis = Vector((near[0].x, 11, floor_at(near[0].x) + 1.6))
        for j in range(SIDES):
            corners = [near[j], far[j], far[j + 1], near[j + 1]]
            middle = sum(corners, Vector()) / 4
            tone = colors["wall"][rng.randrange(3)] if rng.random() > k / 5 else colors["earth"][rng.randrange(3)]
            for triangle in (corners[:3], [corners[0], corners[2], corners[3]]):
                normal = (triangle[1] - triangle[0]).cross(triangle[2] - triangle[0]).normalized()
                quads.face(triangle, normal if normal.dot(axis - middle) > 0 else -normal, tone)


def _steps(quads, colors, rng):
    (y0, y1), (a, b), run = plan.GALLERY_Y, plan.GALLERY_X, plan.GALLERY_RUN
    for k in range(plan.GALLERY_STEPS):
        x, top = a + run * k, -plan.STEP * (k + 1)
        quads.face([(x, y0, top), (x + run, y0, top), (x + run, y1, top), (x, y1, top)], UP, colors["trodden"])
        quads.face([(x, y0, top), (x, y1, top), (x, y1, top + plan.STEP), (x, y0, top + plan.STEP)], Vector((1, 0, 0)), colors["earth"][k % 3])
        if k % 3 == 0:                                                      # un rondin retient la marche
            quads.beam((x - 0.03, y0 + rng.uniform(0.1, 0.5), top + plan.STEP - 0.05), (x - 0.03, y1 - rng.uniform(0.1, 0.5), top + plan.STEP - 0.05), 0.13, colors["wood_dark"])
    for start, end, top in plan.DOORSTEPS:
        quads.box(((start + end) / 2, (y0 + y1) / 2, top - 0.4), AXES, (end - start, y1 - y0 - 0.02, 0.8), colors["trodden"])
    quads.face([(b, y0, plan.MOUTH_Z), (plan.MOUTH_X[1], y0, plan.MOUTH_Z), (plan.MOUTH_X[1], y1, plan.MOUTH_Z), (b, y1, plan.MOUTH_Z)], UP, colors["trodden"])


def _roots(colors, rng):
    """Des racines le long des parois et en travers du plafond, plus grosses vers la sortie."""
    (y0, y1), high, parts = plan.GALLERY_Y, plan.GALLERY_H, []
    for k in range(18):
        x = 123 + 3.7 * k
        side = y0 if k % 2 else y1
        way = 1 if side == y0 else -1
        path = [(x, side + way * 0.05, floor_at(x) - 0.2), (x + 0.8, side + way * 0.12, floor_at(x + 0.8) + 1.7), (x + 1.6, side + way * 0.5, floor_at(x + 1.6) + high - 0.5), (x + 2.6, side + way * rng.uniform(2.0, 4.0), floor_at(x + 2.6) + high + 0.35)]
        parts.append(root(f"racine_galerie_{k}", path, 0.18 + 0.012 * k, colors["bark"], rng))
    return parts


def _glows(colors, rng):
    (y0, y1), parts = plan.GALLERY_Y, []
    for k, x in enumerate((126, 133, 141, 149, 156, 163, 171, 179, 186)):
        side, way = (y0, 1) if k % 2 else (y1, -1)
        parts += shelf_fungus(f"polypore_g{k}", (x, side - way * 0.1, floor_at(x) + rng.uniform(1.3, 2.2)), (0, way, 0), 1.3, colors, rng)
        if k > 6:
            parts += toadstool(f"champignon_g{k}", x + 1.5, side + way * 0.6, floor_at(x + 1.5), rng.uniform(0.4, 0.9), colors, rng)
    return parts


def _mouth(colors, rng):
    """Dehors : des rochers empilés autour de l'ouverture, une grosse racine qui l'enjambe, du lierre qui pend."""
    (y0, y1), x, z, top = plan.GALLERY_Y, plan.MOUTH_X[1], plan.MOUTH_Z, plan.MOUTH_Z + plan.GALLERY_H
    stone = [flat_material(f"gb_roche_{k}", tone) for k, tone in enumerate(((0.40, 0.40, 0.38), (0.36, 0.37, 0.35), (0.31, 0.38, 0.26)))]
    spots = [(x - 1.2, y0 - 1.5, z + 1.0, 2.0), (x - 0.8, y0 - 1.4, z + 3.4, 1.7), (x - 1.4, y1 + 1.5, z + 1.1, 2.1), (x - 0.9, y1 + 1.4, z + 3.6, 1.6), (x - 1.6, 9.4, top + 1.3, 1.6), (x - 1.7, 12.4, top + 1.4, 1.8),
             (x - 4.6, y0 - 1.2, z + 3.2, 2.2), (x - 4.8, y1 + 1.2, z + 3.4, 2.2), (x - 4.4, 11, top + 1.2, 2.4), (x - 8.0, 9.2, top + 0.8, 2.2), (x - 8.2, 12.8, top + 0.8, 2.3), (x + 0.4, y0 - 2.6, z + 0.2, 1.2), (x + 0.6, y1 + 2.4, z + 0.2, 1.1)]
    parts = [blob(f"roche_{k}", r, stone[rng.randrange(3)], subdivisions=2, scale=(rng.uniform(0.95, 1.2), rng.uniform(0.75, 0.9), rng.uniform(0.62, 0.8)), location=(a, b, c)) for k, (a, b, c, r) in enumerate(spots)]
    arch = [(x + 0.9, y0 - 1.9, z - 0.4), (x + 0.3, y0 - 0.5, z + 2.6), (x + 0.1, y0 + 1.2, top + 0.5), (x, 11.5, top + 0.75), (x + 0.2, y1 - 0.6, top + 0.1), (x + 0.4, y1 + 0.6, z + 2.4), (x + 1.2, y1 + 2.0, z - 0.4)]
    parts.append(root("racine_bouche", arch, 0.62, colors["bark"], rng))
    parts.append(root("racine_bouche_b", [(p[0] - 0.7, 22 - p[1], p[2] + 0.35) for p in arch], 0.45, colors["bark"], rng))
    parts.append(ivy("lierre_bouche", [((x + 0.3, 9.4, top + 0.4), (1, 0, 0), 1.1, 1.8, 160), ((x + 0.3, 12.8, top + 0.4), (1, 0, 0), 0.9, 1.4, 120)], rng))
    return parts
