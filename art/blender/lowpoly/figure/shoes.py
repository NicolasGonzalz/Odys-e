"""Chaussures montantes ou basses : semelle crantée, empeigne taillée par plans, lacets croisés."""
from dataclasses import dataclass

from ..limb import Slice, limb
from ..materials import flat_material
from .cloth import tint


@dataclass
class ShoeLook:
    upper: tuple
    toe: tuple
    sole: tuple = (0.20, 0.17, 0.15)
    lace: tuple = (0.55, 0.50, 0.44)
    shaft: float = 0.13     # hauteur de la tige (m) : 0,13 basket, 0,30 botte
    accent: tuple = None    # languette et col


def shoe(look, x, side, turn=0.02):
    """Pied à l'abscisse `x` ; `side` écarte la pointe vers l'extérieur."""
    out = lambda y: x + side * turn * (y + 0.06) * 6
    at = lambda y, z: (out(y), y, z)
    upper, toe = flat_material("cuir_chaussure", look.upper), flat_material("bout_chaussure", look.toe)
    parts = [limb("semelle", [Slice(at(-0.088, 0.020), 0.018, 0.034), Slice(at(-0.070, 0.018), 0.018, 0.043), Slice(at(0.000, 0.019), 0.017, 0.043),
                              Slice(at(0.080, 0.018), 0.018, 0.053), Slice(at(0.140, 0.019), 0.018, 0.050), Slice(at(0.178, 0.023), 0.017, 0.034)],
                  (0, 0, 1), [flat_material("semelle", look.sole)], bevel=0.7),
             limb("empeigne", [Slice(at(-0.084, 0.072), 0.040, 0.028), Slice(at(-0.062, 0.076), 0.046, 0.039), Slice(at(0.000, 0.080), 0.052, 0.041),
                               Slice(at(0.050, 0.068), 0.042, 0.046), Slice(at(0.092, 0.056), 0.029, 0.049, 1), Slice(at(0.140, 0.050), 0.024, 0.045, 1),
                               Slice(at(0.170, 0.042), 0.015, 0.028, 1)], (0, 0, 1), [upper, toe]),
             _shaft(look, x, upper)]
    parts += _laces(look, at)
    return parts


def _shaft(look, x, upper):
    top = look.shaft
    accent = flat_material("col_chaussure", look.accent or tint(look.upper, 0.8))
    return limb("tige", [Slice((x, -0.022, 0.060), 0.056, 0.040), Slice((x, -0.024, 0.60 * top + 0.03), 0.052, 0.043), Slice((x, -0.026, top - 0.022), 0.056, 0.048, 1),
                         Slice((x, -0.026, top - 0.018), 0.060, 0.051, 1), Slice((x, -0.026, top + 0.006), 0.060, 0.051, 1)], (0, 1, 0), [upper, accent])


def _laces(look, at):
    lace, parts = [flat_material("lacet", look.lace)], []
    steps = [(0.072, 0.092), (0.052, 0.108), (0.034, 0.124)]
    z = 0.150
    while z < look.shaft - 0.03:  # sur la tige des bottes
        steps.append((0.036, z))
        z += 0.030
    for i, (y, height) in enumerate(steps):
        for s in (-1, 1):
            a, b = at(y, height), at(y - 0.012 if i < 3 else y, height + 0.016)
            parts.append(limb("lacet", [Slice((a[0] - s * 0.022, a[1] - 0.004, a[2]), 0.0032, 0.0032), Slice((b[0], b[1] + 0.004, (a[2] + b[2]) / 2), 0.0032, 0.0032),
                                        Slice((b[0] + s * 0.022, b[1] - 0.004, b[2]), 0.0032, 0.0032)], (0, 0, 1), lace))
    return parts
