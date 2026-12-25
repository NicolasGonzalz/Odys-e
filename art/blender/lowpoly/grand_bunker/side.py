"""Un côté de salle : un repère à plat contre le mur, pour poser panneaux, rouille et bandes sans penser au monde.
`u` le long du mur, `z` la hauteur, `out` ce qui dépasse vers l'intérieur."""
import math

from mathutils import Vector

from ..quads import UP

SIDES = ("ouest", "est", "sud", "nord")


class Side:
    def __init__(self, axis, at, inside):
        """`axis` : « x » ou « y », la direction du mur ; `at` : l'autre coordonnée ; `inside` : +1 ou -1, où est la salle."""
        self.along = Vector((1, 0, 0)) if axis == "x" else Vector((0, 1, 0))
        self.normal = Vector((0, inside, 0)) if axis == "x" else Vector((inside, 0, 0))
        self.foot = self.normal * inside * at

    def point(self, u, z, out=0.0):
        return self.foot + self.along * u + self.normal * out + UP * z

    def plate(self, quads, u, z, out, material):
        """Un rectangle à plat : `u` et `z` = (début, fin)."""
        quads.face([self.point(u[0], z[0], out), self.point(u[1], z[0], out), self.point(u[1], z[1], out), self.point(u[0], z[1], out)], self.normal, material)

    def block(self, quads, u, z, out, material):
        """Une boîte contre le mur : `out` = (dos, face)."""
        center = self.point(sum(u) / 2, sum(z) / 2, sum(out) / 2)
        quads.box(center, (self.along, self.normal, UP), (u[1] - u[0], out[1] - out[0], z[1] - z[0]), material)


def side_of(room, name):
    return {"ouest": lambda: Side("y", room.x[0], 1), "est": lambda: Side("y", room.x[1], -1),
            "sud": lambda: Side("x", room.y[0], 1), "nord": lambda: Side("x", room.y[1], -1)}[name]()


def rust_patch(quads, colors, side, u, top, wide, fall, out, rng):
    """Une plaque de rouille aux bords rongés, plus longue par endroits ; un cœur plus sombre, décalé."""
    for shrink, name, lift in ((1.0, "rust", 0.0), (0.55, "rust_dark", 0.012)):
        count = max(6, round(wide * shrink / 0.12))
        streaks = [(rng.random(), rng.uniform(0.3, 0.6), rng.uniform(0.45, 1.0)) for _ in range(2)]     # (où, largeur, longueur)
        line = []
        for k in range(count + 1):
            at = k / count
            bulge = min(1.0, 3.2 * math.sin(math.pi * (at * 0.96 + 0.02)))
            long = max([0.32] + [size * max(0.0, 1 - abs(at - where) / spread) for where, spread, size in streaks]) * rng.uniform(0.88, 1.05)
            high = top - 0.3 * (1 - bulge) - rng.uniform(0, 0.12) - 0.25 * (1 - shrink)
            line.append((u + wide * shrink * (at - 0.5), high, high - 0.06 - shrink * fall * long * bulge))
        for (a, high_a, low_a), (b, high_b, low_b) in zip(line, line[1:]):
            quads.face([side.point(a, low_a, out + lift), side.point(b, low_b, out + lift), side.point(b, high_b, out + lift), side.point(a, high_a, out + lift)], side.normal, colors[name])


def chip(quads, colors, side, u, z, size, out, rng):
    ring = [(math.tau * k / 6, size * rng.uniform(0.6, 1.1)) for k in range(6)]
    quads.face([side.point(u + math.cos(a) * r, z + math.sin(a) * r * 0.7, out) for a, r in ring], side.normal, colors["chip"])
