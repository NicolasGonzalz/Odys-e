"""Le devant des grottes : rien ne pousse dans l'axe de l'entrée, on y entre en marchant tout droit."""
import math

LONG_M, HALF_M = 16.0, 2.5


def off_doorsteps(placements, layout):
    """Les éléments semés, sans ceux qui bouchent l'entrée d'une grotte."""
    caves = [(*cave["pos"], math.radians(cave["yaw_deg"])) for cave in layout.data.get("caves", [])]
    return [p for p in placements if not any(_on_doorstep(p, *cave) for cave in caves)]


def _on_doorstep(placement, x, y, yaw):
    east, south = placement.x - x, placement.y - y
    along = east * math.cos(yaw) + south * math.sin(yaw)
    across = south * math.cos(yaw) - east * math.sin(yaw)
    return 0 < along < LONG_M and abs(across) < HALF_M
