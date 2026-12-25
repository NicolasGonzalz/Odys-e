# Faune : mouvements

Dix animaux animés : cerf, biche, sanglier, loup, loup de Gaïa, chien, lapin, écureuil, corbeau, aigle.
Les modèles (`art/blender/sources/faune/*.blend`) ne bougent pas ; les mouvements sont calculés par
`art/blender/faune/`, qui écrit `art/exports/faune/<espèce>.glb` et `.json` (durée, boucle, vitesse au sol, instants
des pas, coups et cris). En cas d'écart avec cette page, c'est le script qui a raison.

État : **ils sont animés, pas encore vivants**. Restent l'IA côté serveur, la viande et les peaux, les sons.

## Quadrupèdes

| Mouvement | Boucle | Qui | Ce qu'on voit |
|---|---|---|---|
| `repos`, `alerte`, `broute` | oui | tous | regarde autour ; tête haute (lapin et écureuil se dressent) ; museau au sol (le loup et le chien flairent) |
| `marche`, `trot`, `course` | oui | tous | pas à quatre temps, diagonales, galop ; lapin et écureuil bondissent |
| `menace` | oui | loups, chien, sanglier | bas sur pattes, oreilles couchées, gueule entrouverte |
| `hurle` | non | loups | museau au ciel |
| `attaque` | non | tous sauf lapin et écureuil | morsure en bondissant, boutoir, coup de bois ou de front |
| `touche`, `mort` | non | tous | sursaut ; les pattes cèdent, il finit sur le flanc |

## Oiseaux

`repos`, `alerte`, `broute` (picore), `marche` (sautille), `envol`, `vol`, `plane`, `atterrit`, `tombe` (touché en vol),
`mort`. Deux jeux d'ailes alternent, pliées ou ouvertes : la fiche le dit (`wings`). Le script ne fait pas monter
l'oiseau : c'est au jeu de l'élever pendant `envol` et de le descendre pendant `atterrit`.

## Vitesses au sol (m/s)

| | marche | trot | course |
|---|---|---|---|
| Cerf | 1,1 | 3,1 | 10,0 |
| Biche | 1,0 | 2,8 | 8,8 |
| Sanglier | 0,8 | 2,7 | 7,0 |
| Loup, loup de Gaïa | 1,0 | 2,8 | 8,9 |
| Chien | 0,8 | 2,3 | 7,1 |
| Lapin | 0,5 | 1,5 | 3,7 |
| Écureuil | 0,5 | 1,2 | 2,6 |

Corbeau : 9 en vol ; aigle : 12. À ces vitesses les pieds ne glissent pas ; `AnimalBody.travel(vitesse)` choisit
l'allure et presse ou ralentit sa cadence.

## Voir et refaire

```sh
godot --path godot -- --offline --at 1930,2628 --look 0,-10 --faune                # les dix, côte à côte
godot --path godot -- --offline --at 1930,2628 --look 0,-10 --faune loup           # un seul, tous ses mouvements
godot --path godot -- --offline --at 1930,2628 --look 0,-10 --faune cerf:course    # un seul mouvement
nice blender -b -t 4 --python art/blender/faune/build.py -- loup cerf              # refaire l'export
scripts/godot_assets.py && godot --headless --path godot --import                  # le donner à Godot
```

- `art/blender/faune/` : `especes.py` (la fiche de chaque espèce : c'est là qu'on règle), `quadrupede.py` et `oiseau.py`
  (les mouvements), `allures.py` (les foulées), `squelette.py` (les pattes calculées).
- `art/blender/mouvements/` : clés et courbes, partagées avec les boss.
- `godot/scripts/animals/` : `animal_body.gd` (corps, allure, pente, ailes), `animal_demo.gd` (répétition).
