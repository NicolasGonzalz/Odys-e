"""La pompe du fusil (armes/fusil_pompe), à part : elle coulisse le long du magasin."""
from lowpoly.variants import pieces

VIEW = (0.1, -1.0, 0.45)


def build():
    return pieces("armes/fusil_pompe", keep=("pompe", "rainure"))
