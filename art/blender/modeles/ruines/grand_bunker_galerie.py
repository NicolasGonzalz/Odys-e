"""Le grand bunker, dernière partie : la galerie de terre et de racines qui descend du tunnel jusqu'en zone 5."""
from lowpoly.grand_bunker.gallery import gallery_parts

OUTLINE = False
CENTERED = False
VIEW = (0.9, -0.5, 0.5)


def build():
    return gallery_parts()
