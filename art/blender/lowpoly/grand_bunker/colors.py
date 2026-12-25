"""Les couleurs du bunker : le béton froid, la rouille et la neige de la planche des Portes, les lueurs de Gaïa."""
from ..materials import flat_material


def palette():
    paint = {"dark": (0.27, 0.28, 0.32), "chip": (0.36, 0.36, 0.39), "floor": (0.40, 0.40, 0.43), "joint": (0.25, 0.26, 0.29), "worn": (0.36, 0.36, 0.38),
             "ceiling": (0.33, 0.34, 0.38), "rust": (0.56, 0.29, 0.15), "rust_dark": (0.40, 0.21, 0.13), "steel": (0.36, 0.22, 0.17), "iron": (0.40, 0.43, 0.48),
             "iron_dark": (0.20, 0.22, 0.26), "yellow": (0.80, 0.56, 0.14), "black": (0.13, 0.13, 0.15), "snow": (0.88, 0.93, 0.99), "ice": (0.66, 0.82, 0.93),
             "wood": (0.52, 0.38, 0.25), "wood_dark": (0.38, 0.27, 0.18), "cloth": (0.36, 0.40, 0.30), "cloth_red": (0.52, 0.20, 0.17), "paper": (0.80, 0.77, 0.68),
             "leather": (0.42, 0.26, 0.17), "blue": (0.25, 0.35, 0.46), "glass": (0.30, 0.42, 0.50), "bark": (0.34, 0.25, 0.17), "moss": (0.27, 0.42, 0.15)}
    colors = {name: flat_material(f"gb_{name}", color) for name, color in paint.items()}
    colors["wall"] = [flat_material(f"gb_beton_{k}", tone) for k, tone in enumerate(((0.51, 0.50, 0.52), (0.49, 0.49, 0.515), (0.53, 0.52, 0.54)))]
    glows = {"neon": ((0.80, 0.90, 1.0), 1.6), "red": ((1.0, 0.24, 0.12), 1.5), "amber": ((1.0, 0.66, 0.24), 1.5), "screen": ((0.35, 0.85, 0.75), 0.9),
             "stasis": ((0.40, 0.80, 0.95), 0.7), "gaia": ((0.35, 1.0, 0.65), 1.2), "violet": ((0.86, 0.36, 0.95), 1.0), "azure": ((0.45, 0.66, 1.0), 1.0)}
    return colors | {name: flat_material(f"gb_{name}", color, emission=power) for name, (color, power) in glows.items()}
