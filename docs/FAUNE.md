# Faune

Dix animaux animés : cerf, biche, sanglier, loup, loup de Gaïa, chien, lapin, écureuil, corbeau, aigle. Deux seulement
ont une variante de pelage, pour la montagne : le lapin des neiges et le loup blanc.
Les modèles (`art/blender/sources/faune/*.blend`) ne bougent pas ; les mouvements sont calculés par
`art/blender/faune/`, qui écrit `art/exports/faune/<espèce>.glb` et `.json` (durée, boucle, vitesse au sol, instants
des pas, coups et cris). En cas d'écart avec cette page, c'est le script qui a raison.

État : **vivants** (T103). Le serveur décide de tout (`server/src/fauna/`), le client montre. Restent : l'équilibrage en
jouant, et l'apaisement des créatures de Gaïa.

## Qui vit où

Chaque troupeau a un territoire, tiré une fois pour toutes par `tools/worldgen/fauna.json` et rangé dans la carte.

| Zone | Animaux |
|---|---|
| Plaine de l'abri | cerf, biche, lapin, écureuil, corbeau ; sanglier à plus de 220 m du centre de stase |
| Bois de la lisière | loup, cerf, sanglier, écureuil |
| Ville | chiens errants, corbeau, lapin, écureuil |
| Forêt de la centrale | loup de Gaïa, sanglier, biche, corbeau |
| Montagne des Portes | lapin des neiges et loup blanc (au-dessus de 40 m), aigle, cerf |
| Forêt du Cœur | loup de Gaïa, biche, cerf, écureuil, aigle |

Un troupeau s'éveille quand un joueur passe à moins de 165 m et se rendort à plus de 200 m. Un animal tué est remplacé
après 8 minutes, hors de vue. Rien n'est sauvegardé.

## Comportements

| Caractère | Qui | Ce qu'il fait |
|---|---|---|
| Craintif | cerf, biche, lapin, écureuil | lève la tête, puis fuit ; les petits zigzaguent |
| Territorial | sanglier | menace, puis charge si on insiste ou si on le blesse ; finit par lâcher |
| Chasseur | loups, chiens | hurlent (pas les chiens), approchent en meute, mordent, reculent, recommencent ; blessés à moins de 25 %, ils fuient |
| Oiseau | corbeau, aigle | s'envole, plane, revient se poser quand on est parti |

- **Approcher** : accroupi, on est remarqué 2,5 fois moins loin ; de dos, deux fois moins ; en courant, un tiers de plus.
- **La nuit**, loups et chiens remarquent les joueurs 1,4 fois plus loin.
- **Bruit** : un coup de feu fait fuir les craintifs à 75 m et attire les chasseurs à 55 m. L'arc et l'arbalète sont muets.

## Chasser

Une carcasse reste 4 minutes. On la dépèce en la frappant (1 à 4 entailles de 0,7 s selon la
taille) : on se penche, une main tient la bête, l'autre taille ; les autres joueurs voient le geste. Avec une lame (couteau, haches) :
toute la viande et les peaux ; avec autre chose : la moitié de la viande, pas de peau. PV, dégâts, vitesses et butin de
chaque animal sont dans `data/creatures.txt` ([DATA_FORMAT.md](DATA_FORMAT.md)).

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

## Les bêtes libérées

Vingt territoires de loups de Gaïa attendent dans les zones 1 à 4 (`tools/worldgen/fauna.json`, « freed », à plus de 260 m du départ). Dans la
carte, leur nom commence par `libere/` : le serveur ne les peuple qu'une fois la muraille tombée.

## Voir et refaire

```sh
godot --path godot -- --offline --at 1930,2628 --look 0,-10 --faune                # les dix, côte à côte
godot --path godot -- --offline --at 1930,2628 --look 0,-10 --faune loup           # un seul, tous ses mouvements
godot --path godot -- --offline --at 1930,2628 --look 0,-10 --faune cerf:course    # un seul mouvement
nice blender -b -t 4 --python art/blender/faune/build.py -- loup cerf              # refaire l'export
scripts/godot_assets.py && godot --headless --path godot --import                  # le donner à Godot
```

- `art/blender/faune/` : `especes.py` (la fiche de chaque espèce : c'est là qu'on règle ; `VARIANTES` pour les pelages), `quadrupede.py` et `oiseau.py`
  (les mouvements), `allures.py` (les foulées), `squelette.py` (les pattes calculées).
- `art/blender/mouvements/` : clés et courbes, partagées avec les boss.
- `godot/scripts/animals/` : `animal_body.gd` (corps, allure, pente, ailes), `animals_view.gd` (ceux du serveur),
  `animal_voice.gd` (sons), `carcass.gd` (invite de dépeçage), `animal_demo.gd` (répétition).
- `art/audio/recettes/betes.py` : les voix, toutes fabriquées par calcul.

Pour voir une rencontre sans jouer : `godot --path godot -- --solo --trial 488,2205 --aim --strike` (la meute de la lisière ;
`--aim` regarde l'animal le plus proche).
