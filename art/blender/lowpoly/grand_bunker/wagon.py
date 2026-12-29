"""Le wagon qui relie la Grande Porte au cœur de la montagne : une petite rame blindée. Ses portes coulissantes sont un modèle à
part (modeles/objets/wagon_porte.py), que le client ferme pour le trajet (godot/scripts/quest/ride_view.gd).

Repère : le milieu du plancher ; +x vers le quai, les deux bouts selon y. Le poste de commande fait face à la porte."""
import math

from mathutils import Vector

from ..quads import UP
from ..sign import lettering
from .plan import plan
from .props import suitcase
from .shell import AXES

SKIN, EDGE = 0.12, 0.2
WALL_TOP, SHOULDER = 2.95, 0.5                 # au-dessus, le toit rentre en pan coupé
SILL, HEAD = 1.15, 2.35                        # les vitres
WINDOWS = ((1.95, 3.75), (4.05, 5.85))         # le long de la rame, de part et d'autre du milieu


def wagon(quads, colors, track_x):
    """Les pièces qui ne sont pas des boîtes sont rendues à part (lettres)."""
    x = sum(track_x) / 2
    _hull(quads, colors, x)
    for way in (-1, 1):
        _side(quads, colors, x, way)
        _end(quads, colors, x, way)
        _bogie(quads, colors, x, way)
        _seats(quads, colors, x, way)
    _roof(quads, colors, x)
    _console(quads, colors, x)
    _things(quads, colors, x)
    right = x + plan.WAGON["size"][0] / 2
    pale = (0.84, 0.86, 0.88)
    return [lettering("ODYSSÉE", 0.42, pale, (right + 0.05, 4.0, 2.64)), lettering("W-07", 0.42, pale, (right + 0.05, -4.0, 2.64)),
            lettering("GRANDE PORTE             CŒUR", 0.115, pale, (x - 1.7 + EDGE + 0.05, 0, 2.02))]


def _box(quads, x, y, z, material):
    quads.box(Vector((sum(x) / 2, sum(y) / 2, sum(z) / 2)), AXES, (abs(x[1] - x[0]), abs(y[1] - y[0]), abs(z[1] - z[0])), material)


def _size():
    wide, long, high = plan.WAGON["size"]
    return wide / 2, long / 2, high


def _hull(quads, colors, x):
    """Le châssis, le plancher usé, et le long côté du mur : ses vitres de part et d'autre du poste de commande."""
    half, end, _high = _size()
    _box(quads, (x - half, x + half), (-end, end), (-0.35, -0.02), colors["iron_dark"])
    _box(quads, (x - half + EDGE, x + half - 0.02), (-end + EDGE, end - EDGE), (-0.03, 0.0), colors["worn"])
    _box(quads, (x + half - 0.35, x + half - 0.05), (-1.5, 1.5), (0.0, 0.015), colors["yellow"])
    for way in (-1, 1):
        _pierced(quads, colors, x - half, 1, way, 0.0)


def _side(quads, colors, x, way):
    """Le côté du quai : la porte au milieu, son cadre, son rail, la bande de danger."""
    half, end, _high = _size()
    door = plan.WAGON["door"] / 2
    right = x + half
    _pierced(quads, colors, right, -1, way, door)
    _box(quads, (right - 0.02, right + 0.05), (way * (door + 0.02), way * (door + 0.18)), (0.0, WALL_TOP), colors["yellow"])
    _box(quads, (right, right + 0.06), (way * 0.0, way * (2 * door + 0.2)), (WALL_TOP - 0.03, WALL_TOP + 0.07), colors["iron_dark"])
    for k in range(7):
        y = way * (door + 0.45 + 0.65 * k)
        _box(quads, (right, right + 0.035), (y, y + way * 0.32), (0.30, 0.52), colors["yellow" if k % 2 else "black"])


def _pierced(quads, colors, edge, inward, way, start):
    """Une paroi percée de deux vitres, son cadre sombre, ses nervures ; `inward` : le sens de l'intérieur."""
    _half, end, _high = _size()
    skin = (edge, edge + inward * SKIN)
    _box(quads, skin, (way * start, way * end), (0.0, SILL), colors["blue"])
    _box(quads, skin, (way * start, way * end), (HEAD, WALL_TOP), colors["blue"])
    posts = [start, *[at for window in WINDOWS for at in window], end]
    for a, b in zip(posts[::2], posts[1::2]):
        _box(quads, skin, (way * a, way * b), (SILL, HEAD), colors["blue"])
    frame = (edge - inward * 0.03, edge + inward * (SKIN + 0.03))
    for a, b in WINDOWS:
        for low in (SILL - 0.05, HEAD - 0.03):
            _box(quads, frame, (way * (a - 0.05), way * (b + 0.05)), (low, low + 0.08), colors["iron_dark"])
        for at in (a - 0.05, b - 0.03):
            _box(quads, frame, (way * at, way * (at + 0.08)), (SILL + 0.03, HEAD - 0.03), colors["iron_dark"])
    inside = edge + inward * SKIN
    _box(quads, (inside, inside + inward * 0.025), (way * max(start + 0.2, 0.9), way * (end - EDGE)), (0.92, 1.02), colors["yellow"])


def _end(quads, colors, x, way):
    """Le bout : un pare-brise en deux vitres, deux phares, un tampon rayé."""
    half, end, _high = _size()
    skin, out = (way * end, way * (end - SKIN)), way * end
    _box(quads, (x - half, x + half), skin, (0.0, SILL + 0.1), colors["blue"])
    _box(quads, (x - half, x + half), skin, (HEAD, WALL_TOP), colors["blue"])
    for a, b in ((-half, -half + 0.3), (-0.12, 0.12), (half - 0.3, half)):
        _box(quads, (x + a, x + b), skin, (SILL + 0.1, HEAD), colors["blue"])
    _box(quads, (x - half + 0.45, x + half - 0.45), (way * (end - 0.02), way * (end - SKIN + 0.02)), (WALL_TOP, WALL_TOP + 0.42), colors["blue"])
    for side in (-1, 1):
        _box(quads, (x + side * 0.85, x + side * 1.35), (out, out + way * 0.10), (0.55, 0.85), colors["iron_dark"])
        _box(quads, (x + side * 0.92, x + side * 1.28), (out + way * 0.10, out + way * 0.13), (0.61, 0.79), colors["neon"])
    _box(quads, (x - half + 0.1, x + half - 0.1), (out, out + way * 0.22), (-0.28, 0.10), colors["iron_dark"])
    for k in range(5):
        at = x - 1.4 + 0.6 * k
        _box(quads, (at, at + 0.3), (out + way * 0.22, out + way * 0.235), (-0.24, 0.06), colors["yellow"])


def _roof(quads, colors, x):
    """Deux pans coupés, le dessus et ses trois aérateurs, la rampe lumineuse et les deux barres où se tenir."""
    half, end, high = _size()
    rise = high - 0.1 - WALL_TOP
    slope = Vector((-SHOULDER, 0, rise)).normalized()
    for side in (-1, 1):
        along = Vector((slope.x * side, 0, slope.z))
        middle = Vector((x + side * (half - SHOULDER / 2 - 0.03), 0, WALL_TOP + rise / 2 - 0.02))
        quads.box(middle, (along, Vector((0, 1, 0)), Vector((along.z, 0, -along.x))), (math.hypot(SHOULDER, rise) + 0.06, 2 * end, 0.08), colors["iron"])
    _box(quads, (x - half + SHOULDER - 0.04, x + half - SHOULDER + 0.04), (-end, end), (high - 0.16, high - 0.04), colors["iron"])
    for y in (-4.2, 0.0, 4.2):
        _box(quads, (x - 0.6, x + 0.6), (y - 0.8, y + 0.8), (high - 0.04, high + 0.14), colors["iron_dark"])
    _box(quads, (x - 0.14, x + 0.14), (-end + 1.0, end - 1.0), (high - 0.24, high - 0.17), colors["neon"])
    for side in (-0.62, 0.62):
        quads.beam((x + side, -end + 0.4, 2.42), (x + side, end - 0.4, 2.42), 0.05, colors["yellow"])
        for y in (-5.0, -1.7, 1.7, 5.0):
            quads.beam((x + side, y, 2.42), (x + side, y, high - 0.15), 0.045, colors["yellow"])
        for k in range(9):
            y = -5.4 + 1.35 * k
            quads.box((x + side, y, 2.28), AXES, (0.02, 0.05, 0.24), colors["leather"])
            quads.box((x + side, y, 2.13), AXES, (0.03, 0.17, 0.05), colors["iron_dark"])


def _seats(quads, colors, x, way):
    """Une banquette sous les vitres du mur, une plus courte au bout, côté quai ; un filet à bagages, un poteau."""
    half, end, _high = _size()
    left, right = x - half + SKIN + 0.02, x + half - SKIN - 0.02
    for (near, far), inward, (a, b) in (((left, left + 0.52), 1, (1.25, end - 0.35)), ((right, right - 0.52), -1, (2.2, end - 0.35))):
        _box(quads, (near, far), (way * a, way * b), (0.38, 0.47), colors["wood_dark"])
        count = round((b - a) / 0.62)
        for k in range(count):
            y0, y1 = a + (b - a) * k / count + 0.03, a + (b - a) * (k + 1) / count - 0.03
            torn = (k * 7 + (inward > 0) * 3 + (way > 0)) % 5 == 0
            _box(quads, (near + inward * 0.06, far), (way * y0, way * y1), (0.47, 0.51 if torn else 0.56), colors["wood" if torn else "cloth_red"])
            _box(quads, (near + inward * 0.03, near + inward * 0.10), (way * y0, way * y1), (0.60, 0.90), colors["cloth_red"])
        for at in (a + 0.15, (a + b) / 2, b - 0.15):
            _box(quads, (near + inward * 0.1, near + inward * 0.42), (way * at, way * (at + 0.07)), (0.0, 0.38), colors["iron_dark"])
        if inward > 0:
            _box(quads, (near, near + 0.38), (way * a, way * b), (2.47, 2.50), colors["steel"])
            quads.beam((near + 0.38, way * a, 2.56), (near + 0.38, way * b, 2.56), 0.04, colors["steel"])
    quads.beam((x + 0.62, way * 1.75, 0.0), (x + 0.62, way * 1.75, 2.42), 0.055, colors["yellow"])


def _console(quads, colors, x):
    """Le poste de commande, face à la porte : le levier, deux cadrans, et la ligne au-dessus, d'un bout à l'autre."""
    left = x - plan.WAGON["size"][0] / 2 + EDGE
    _box(quads, (left - 0.08, left), (-0.95, 0.95), (0.0, WALL_TOP - 0.02), colors["iron"])
    _box(quads, (left, left + 0.42), (-0.6, 0.6), (0.0, 0.95), colors["iron_dark"])
    tilt = math.radians(28)
    lean, up = Vector((math.cos(tilt), 0, -math.sin(tilt))), Vector((math.sin(tilt), 0, math.cos(tilt)))
    top = Vector((left + 0.23, 0, 1.03))
    quads.box(top, (lean, Vector((0, 1, 0)), up), (0.52, 1.24, 0.10), colors["iron"])
    for y, tone in ((-0.42, "screen"), (-0.16, "amber")):
        quads.box(top + up * 0.055 + Vector((0, y, 0)), (lean, Vector((0, 1, 0)), up), (0.24, 0.19, 0.02), colors[tone])
    quads.box(top + up * 0.06 + Vector((0, 0.3, 0)), (lean, Vector((0, 1, 0)), up), (0.38, 0.14, 0.03), colors["black"])
    grip = top + Vector((0, 0.3, 0))
    quads.beam(grip, grip + up * 0.34 - lean * 0.10, 0.05, colors["steel"])
    _box(quads, (grip.x + 0.03, grip.x + 0.17), (0.18, 0.42), (grip.z + 0.30, grip.z + 0.38), colors["red"])
    _box(quads, (left, left + 0.03), (-0.9, 0.9), (1.55, 2.2), colors["black"])
    _box(quads, (left + 0.03, left + 0.045), (-0.62, 0.62), (1.74, 1.77), colors["iron"])
    for k in range(5):
        quads.box((left + 0.045, -0.62 + 0.31 * k, 1.755), AXES, (0.04, 0.09, 0.09), colors["gaia" if k == 0 else "amber" if k == 4 else "iron"])


def _bogie(quads, colors, x, way):
    """Un chariot : deux essieux, quatre roues taillées à huit pans."""
    y = way * 4.1
    for side in (-0.85, 0.85):
        quads.box((x + side, y, -0.62), AXES, (0.14, 2.3, 0.22), colors["rust_dark"])
        for at in (y - 0.75, y + 0.75):
            for turn in (0, math.pi / 4):
                c, s = math.cos(turn), math.sin(turn)
                quads.box((x + side - math.copysign(0.13, side), at, -0.72), (Vector((1, 0, 0)), Vector((0, c, s)), Vector((0, -s, c))), (0.10 + 0.01 * (turn > 0), 0.56, 0.56), colors["steel"])
    for at in (y - 0.75, y + 0.75):
        quads.beam((x - 0.8, at, -0.72), (x + 0.8, at, -0.72), 0.12, colors["iron_dark"])


def _things(quads, colors, x):
    """Ce que les derniers passagers ont laissé."""
    suitcase(quads, colors, x - 0.35, 5.3, 0.4, "leather")
    suitcase(quads, colors, x + 0.2, -5.4, 1.2, "blue", fallen=True)
    for y, tone in ((-3.6, "leather"), (3.0, "cloth"), (4.5, "blue")):
        quads.box((x - 1.36, y, 2.66), AXES, (0.32, 0.62, 0.30), colors[tone])
