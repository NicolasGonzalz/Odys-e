"""Station de métro inondée : dimensions communes aux trois parties (salle, bouches, rame).

Repère : x le long des voies, y vers le nord, z = 0 sur le quai. Les deux bouches sortent en x = ±STAIR_TOP_X.
Les collisions (tools/worldgen/elements.json, « metro ») et le trou du relief (world_layout.json) suivent
ces mêmes dimensions."""

HALL_X, HALL_Y = 16.0, 7.0          # demi-longueur, demi-largeur de la salle
STREET_Z = 5.4                      # la rue, au-dessus du quai
TRACK_Z = -0.9                      # fond de la fosse des voies (y > 0)
BASE_Z = -1.3                       # dessous de la dalle
VAULT_LOW, VAULT_TOP = 2.7, 3.8     # voûte au ras des murs, à la clé
STAIR_Y, STAIR_HALF = -4.0, 2.0     # axe et demi-largeur des escaliers
STAIR_BOTTOM_X, STAIR_TOP_X = 18.0, 28.0
OPEN_X = 22.0                       # au-delà, l'escalier est à ciel ouvert
CORRIDOR_H, STAIR_CEILING = 2.8, 4.7
STEPS = 26
TRACK_STEPS_X = (-13.0, 10.0)       # escaliers de service, du quai à la fosse
