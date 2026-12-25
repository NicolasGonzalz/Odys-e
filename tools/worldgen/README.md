# Génération du monde

Outils qui construisent la **base de la carte** d'Odyssée à partir d'un seul fichier : `world_layout.json`.
Le résultat final est le **fichier monde** `output/odyssee.world`, lu à l'identique par le serveur et par
le client Godot (format : `docs/WORLD_FORMAT.md`).

| Fichier | Rôle |
|---|---|
| `world_layout.json` | **Source unique** de la géographie : zones, sous-régions, rivière, lac, chemins, lieux, boss, artefacts, cocons, brouillard toxique. Relevé sur `art/concepts/monde/carte-du-monde-plan.png` |
| `generate_terrain.py` | Génère le relief (heightmap), ses fichiers dérivés et la carte des couleurs du sol |
| `export_world.py` | Écrit le **fichier monde** `output/odyssee.world` (relief, trous, collisions, marqueurs) |
| `export_decor.py` | Écrit le **décor du client** `output/decor.bin` (végétation, rochers, immeubles, maisons ; affichage seulement) |
| `elements.json` | Catalogue des éléments : forme provisoire **ou modèle Blender** |
| `scatter_rules.json` | Végétation et détails par zone : éléments, densités, bosquets, altitudes, pentes |
| `colormap.py` | Couleurs du sol, dont les rues de la ville (même quadrillage que `odyssee_world/streets.py`) |
| `odyssee_world/` | Le code commun, une notion par fichier (plan, blockout, dispersion, ville, relief) |
| `dry_run.py` | Calcule la dispersion du décor et la vérifie, avec un aperçu |
| `check_access.py` | Vérifie que chaque lieu, boss et grotte se rejoint à pied, d'après les pentes (les murs et le décor : `tests/test_world_access.cpp`) |
| `preview.py` | Dessine l'aperçu `output/preview.png` (zones, eau, relief, lieux) |
| `output/` | Fichiers générés, versionnés via Git LFS |

Repère : **x vers l'est, y vers le sud**, origine au coin nord-ouest, en mètres. Monde : 4032 × 3024 m.
Toute l'eau (rivière, lac, mares) est au **niveau 0 m** : un seul plan d'eau suffit.

## Régénérer

```sh
pip install -r tools/worldgen/requirements.txt   # une fois (numpy, Pillow)
python3 tools/worldgen/generate_terrain.py        # ~15 s
python3 tools/worldgen/export_world.py            # fichier monde, < 1 s
python3 tools/worldgen/export_decor.py            # décor du client, ~10 s
```

Le résultat est **déterministe** (graine fixe) : même plan → même relief, même fichier monde à l'octet
près. Un fichier monde changé change son empreinte : serveur et client doivent recevoir le même.

Relief détaillé (section `relief` de `world_layout.json`) : collines dans la plaine, ravins en gradins,
buttes à deux étages, rochers affleurants tirés au hasard (graine fixe, jamais sur les chemins, lieux,
eau, grottes ni près du départ), petite falaise au-dessus de chaque entrée de grotte de montagne, puis
**facettes low-poly** : triangles plans de 8 m aux sommets décalés de ±0,5 m (chemins, lieux et eau
restent nets ; autour des grottes, le relief fin est gardé).

## Blockout : spawn, lieux, grottes (`odyssee_world/blockout_plan.py`)

Blocs pour juger tailles et trajets, écrits dans le fichier monde (section `BOXS`) et dessinés par le
client Godot (`blockout_view.gd`).

- **Centre de stase** semi-enterré : salle des capsules, couloir, sortie vers le sud ; le marqueur de
  spawn est dans la salle (réveil dans la capsule).
- **Lieux, boss, artefacts, cocons** : marqueurs nommés (section `MARK`).
- **Grottes** (`caves` dans `world_layout.json`, dimensions dans `cave_shapes`) : tunnel, salle et point
  de loot.
  - `montagne` : sous le relief. `generate_terrain.py` fait un replat devant l'entrée ; le tunnel et la
    salle sont en roche **sous** le relief. Une heightmap n'a pas de plafond : on ne creuse pas le
    relief, on **perce** les cases là où le tunnel sort de la pente (section `HOLE`).
  - `butte` : butte rocheuse creuse posée sur un terrain plat (rien à percer).

## Décor dispersé (`export_decor.py`, `dry_run.py`)

`scatter_rules.json` dit quoi pousser où (végétation, rochers, épaves, immeubles de la ville).
`export_decor.py` écrit le résultat dans `output/decor.bin`, que le client Godot dessine par
milliers d'instances (`godot/scripts/decor_view.gd`) avec les modèles Blender de
`art/exports/vegetation/` (champ `mesh` de `elements.json`), ou les formes provisoires sinon.
C'est **seulement de l'affichage** : le serveur ne le lit pas, et on traverse encore ces éléments.

```sh
python3 tools/worldgen/dry_run.py
```

Affiche le nombre d'éléments par type, vérifie les règles (rien dans l'eau ni sur les chemins, tout
dans une zone) et dessine `output/scatter_preview.png`.

> Le relief versionné (`heightmap.png`, `odyssee.world`) date d'une version antérieure du
> générateur : relancer `generate_terrain.py` aujourd'hui donne une carte un peu différente, donc un
> nouveau fichier monde à redéployer sur le serveur. Pour ne changer que les couleurs, appeler
> `colormap.write_colormap` sur la heightmap versionnée.

## Eau dormante, serres et marais

- `odyssee_world/flood.py` : nappe d'eau des rues de la ville et des Terres noyées (affichage seulement, on y marche).
- `odyssee_world/greenhouses.py`, `odyssee_world/stilt_village.py` : les serres de Gaïa et le village sur pilotis, placés à la main.
- `odyssee_world/toxic.py` : places des nuages chimiques violets (affichage pour l'instant).

## Ville (`odyssee_world/city.py`, `odyssee_world/streets.py`)

Quadrillage de 70 m calé sur la route du pont. Chaque îlot reçoit deux rangées d'immeubles face aux
rues, une cour au milieu ; 13 % des îlots sont des parcs. Les rues portent voitures, lampadaires,
arbres et gravats. Les **boutiques** (`SHOPS`) se visitent : leur champ `loot` dans `elements.json`
place les meubles à fouiller, exportés comme marqueurs de butin dans le fichier monde (le serveur en
fait des ressources, `server/src/resources/CaveLoot.cpp`). Elles ne sont posées que sur un sol presque plat.

## Vérifications faites

- Lieux à la bonne hauteur (Grande Porte à 180 m sur son plateau, départ à ~10 m).
- Col du plateau : montée continue de ~25 m à ~150 m, puis le plateau de la Porte.
- Terrain praticable (pentes < 45°, la limite de `shared/sim`) : 99–100 % des zones 1, 2, 3 et 5 ;
  65 % de la montagne (vallées praticables, crêtes infranchissables).
