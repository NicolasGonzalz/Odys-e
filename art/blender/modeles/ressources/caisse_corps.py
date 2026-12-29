"""La caisse de survivant sans son couvercle (caisse_couvercle), que le jeu fait glisser. Voir caisse_survivant.py."""
from modeles.ressources.caisse_survivant import _body, _handles, _metal

CENTERED = False
ICON = False


def build():
    return [*_body(), *_metal(), *_handles()]
