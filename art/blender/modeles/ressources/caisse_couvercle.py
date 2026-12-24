"""Le couvercle de la caisse de survivant et ce qui est posé dessus ; son origine est au ras du haut de la caisse."""
from modeles.ressources.caisse_survivant import _lid, _on_top

CENTERED = False
ICON = False


def build():
    return [*_lid(), *_on_top()]
