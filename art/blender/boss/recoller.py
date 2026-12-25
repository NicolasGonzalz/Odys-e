"""Recolle au corps d'un boss les pièces qui flottent à côté (voir check_loose.py) : chacune glisse jusqu'à ce qu'elle touche."""
from mathutils import Vector

from check_loose import AIRBORNE, clusters, pieces_of, split_held, tree_of

SEEN_GAP_M, REACH_M, OVERLAP_M = 0.04, 0.9, 0.03  # au-delà de REACH_M, ce n'est pas une pièce mal posée


def attach_loose(model):
    """Déplace les sommets des pièces en l'air du plus court chemin vers le corps. Renvoie le nombre de groupes recollés."""
    pieces = [p for p in pieces_of(model) if not any(word in p.material for word in AIRBORNE)]
    held, waiting = split_held(pieces, 0.0)
    body, moves = tree_of(held), {}
    for group in clusters(waiting):
        point, target, gap = _closest(group, body)
        if SEEN_GAP_M < gap < REACH_M:
            shift = (target - point) * (1 + OVERLAP_M / gap)
            moves.update({_key(p): shift for piece in group for p in piece.points})
    _move(model, moves)
    return len({tuple(shift) for shift in moves.values()})


def _closest(group, body):
    found = [(p, *body.find_nearest(p)[::3]) for piece in group for p in piece.points]
    return min(found, key=lambda hit: hit[2])


def _key(point):
    return tuple(round(c, 4) for c in point)


def _move(model, moves):
    back = model.matrix_world.inverted()
    for vertex in model.data.vertices:
        world = model.matrix_world @ vertex.co
        if _key(world) in moves:
            vertex.co = back @ Vector(world + moves[_key(world)])
