"""Variantes d'un modèle : le même objet avec d'autres couleurs (gourde pleine, viande cuite)."""
import importlib.util
from pathlib import Path

MODELS = Path(__file__).resolve().parent.parent / "modeles"


def recolored(name, **colors):
    """Le module `catégorie/modèle`, dont les constantes de couleur données sont remplacées."""
    path = MODELS / f"{name}.py"
    spec = importlib.util.spec_from_file_location(path.stem + "_variante", path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    for key, color in colors.items():
        if not hasattr(module, key):
            raise SystemExit(f"{name} n'a pas de couleur {key}")
        setattr(module, key, color)
    return module


def pieces(name, keep=(), drop=()):
    """Une partie des pièces de `catégorie/modèle`, d'après le début de leur nom : seulement `keep`, ou tout sauf
    `drop`. Pour animer à part un barillet, une pompe, une corde. Les autres pièces sont supprimées."""
    import bpy
    kept = []
    for part in recolored(name).build():
        wanted = part.name.startswith(tuple(keep)) if keep else not part.name.startswith(tuple(drop))
        if wanted:
            kept.append(part)
        else:
            bpy.data.objects.remove(part, do_unlink=True)
    return kept
