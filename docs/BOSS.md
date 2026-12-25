# Boss

Mouvements, durées et instants des coups. Les valeurs viennent de `art/blender/boss/<boss>.py`, qui les écrit
dans `art/exports/boss/<boss>.json` : en cas d'écart, c'est le script qui a raison.

État : **cinq boss se combattent** : la Sentinelle, la Mère des marais, le Décontamineur, le fourgon U-12 et le Foreur. Le
serveur les fait vivre (`server/src/boss/`) : réveil, déplacements, choix des attaques, dégâts, mort. Le client ne fait que
montrer. Le Cœur originel et la Tisseuse ne sont que modélisés.

## Les arènes

Chaque boss a la sienne, pour qu'on ne le traîne pas à travers la carte et qu'il ne se coince pas. Elle se
ferme dès que le boss se bat et qu'un joueur est dedans.

| Boss | Arène | Comment elle se ferme |
|---|---|---|
| Fourgon U-12 (`gardien_recrutement`) | place du centre de recrutement (2025, 1300), close de barrières, une ouverture sur chaque rue | des barrières sortent de la chaussée en travers des trois rues |
| La Mère des marais (`mere_des_marais`), 12,5 m | clairière des serres (3412, 1452), cercle de racines de 43 m, une brèche à l'ouest ; elle est enracinée | les racines et les ronces poussent dans la brèche |
| Le Décontamineur (`decontamineur`), mini-boss | cave sous une serre au plancher pourri (3351, 1470) : on tombe chez lui | une grille tombe dans la porte de l'escalier |
| La Sentinelle (`sentinelle_portes`) | plateau devant la Grande Porte (588, 610), murs pare-balles pour s'abriter, anneau de blizzard | le blizzard s'épaissit, on ne voit plus à travers |
| Le Foreur (`foreur`), mini-boss | mine de glace (`grotte_07`, entrée en 610, 210) : tunnel, grande salle, quatre piliers de glace qui l'arrêtent | des rochers bouchent la sortie du tunnel |

Règles communes : on peut entrer pendant le combat (la fermeture s'écarte devant celui qui arrive), pas sortir. Tirer sur le
boss depuis l'extérieur ne lui fait rien. L'arène se rouvre à sa mort, ou quand il n'y a plus personne dedans ; le boss
rentre alors chez lui et se répare.

Le mur est une **enceinte** (`shared/src/sim/Enclosure.cpp`), un disque ou une boîte que la simulation partagée rend solide
pour qui est dedans : client et serveur calculent la même chose. Le serveur l'annonce (`ArenaState`, docs/NETWORK.md) et
`godot/scripts/boss/arena_gates.gd` montre ce qui bloque, avec les sons `arene_*`.

Code : `tools/worldgen/odyssee_world/arenas.py` (racines, place, Grande Porte), `cave_shapes.mine` dans
`world_layout.json`, `cellar_view.gd` et `mood/snow_air.gd` côté client. `tests/test_world_access.cpp` vérifie, avec un
joueur simulé, qu'on atteint chaque arène à pied.

## Corps, coups reçus et déplacements

Le corps d'un boss est un segment, de la queue au nez, épaissi d'un rayon (`BossShape`) : il tourne avec lui. Il sert à trois
choses : ce qui le bloque dans le décor, où portent les coups des joueurs, et ce qui repousse un joueur collé à lui. Les bras,
la lance et la queue du Foreur n'en font pas partie : on passe à travers.

En marchant, un boss bloqué cherche un cap libre sur 2,6 m et contourne en gardant son côté (`BossMotion.cpp`). S'il mord dans
un mur en se tournant, il s'en dégage. `tests/test_boss_ground.cpp` les fait se battre dix minutes chacun dans leur vraie
arène : jamais plus de 5 s sur place en marchant, jamais plus de 1 s contre un mur.

Pour voir ou tirer sous terre (cave, mine), un point est à l'air libre s'il y a un sol en dessous (`Sight.cpp`).

## La Sentinelle des Portes (zone 4)

Neuf mètres, lente. Principe : chaque attaque **s'annonce longtemps, frappe vite, puis laisse une ouverture**.

| Mouvement | Annonce | Coup | Ouverture | Comment s'en sortir |
|---|---|---|---|---|
| Rafale (`rafale`) | 1,3 s : les tubes tournent à vide et sifflent | 3 s de tir, de sa droite à sa gauche | 1,5 s | se mettre à couvert, ou courir dans le sens inverse du balayage |
| Coup de bouclier (`coup_bouclier`) | 1,5 s : le bouclier monte au-dessus de l'épaule | onde de choc au sol, 14 m | 0,8 s bouclier planté, puis 1,3 s | reculer, sauter l'onde, puis frapper |
| Charge (`charge_elan`, `charge`, `charge_choc`) | 1,5 s : alarme, recul, le pied racle | course à 7,5 m/s derrière le bouclier | 1,8 s après le choc | s'écarter au dernier moment |
| Balayage (`balayage`) | 1 s : l'œil rougit | 3,5 s de faisceau, 120° | 1,5 s | se cacher : vu, on est la prochaine cible |
| Surchauffe (`surchauffe_*`) | alarme, elle se cabre | aucun | tant qu'elle dure : **réacteur ouvert, point faible** | c'est le moment d'attaquer |

| Attaque | Dégâts (un survivant a 100 PV) |
|---|---|
| Rafale | 6 par balle, une dizaine par seconde tant qu'on est dans l'axe |
| Coup de bouclier | 50 dessous, 25 par l'onde (rien si on la saute) |
| Charge | 40, et projeté |

**Son comportement.** Elle dort devant la Grande Porte et s'éveille à 28 m (ou au premier coup). Elle se tourne en
marchant, attaque selon la distance, évite de répéter la même attaque et change de cible à plusieurs. Après
3 attaques elle surchauffe 6 s ; si sa charge finit dans un mur, elle surchauffe tout de suite. Quand elle ne voit
plus personne, elle balaie avec son faisceau. Sous 40 % de vie, elle enchaîne plus vite. Elle ne sort pas de son
arène (48 m) ; quand il n'y a plus personne, elle rentre et se rendort, réparée.

**Sa vie.** 800 PV, plus 500 par joueur en plus au réveil. Le blindage ne laisse passer que 20 % des dégâts ; réacteur
ouvert et de face, tout passe ; pendant une charge, le bouclier arrête ce qui vient de devant. Résistances :
contondant −25 % (faiblesse), tranchant 50 %, perçant 25 %, balle 0 %. Vaincue, elle laisse un sac (provisoire :
lingots, pièces d'arme, piles) et revient 30 minutes après ; sa mort n'est pas sauvegardée.

Durée d'un combat, mesurée avec un joueur simulé (20 combats par arme) : pistolet 1 min, arbalète 4 min,
pied-de-biche 6 min 30, lance 9 min, hache de pierre plus de 12 min.

Autres : `eteinte` (avant le combat), `reveil` (6 s), `repos`, `marche` (2,2 m/s), `touchee`, `mort` (7 s).

## Les boss à fiche

Les quatre autres partagent le même cerveau (`BrawlerBrain.cpp`) et les mêmes sortes de coups (`BrawlerBlows.cpp`) ; chacun est
décrit par une fiche, `server/src/boss/sheets/<boss>.cpp`. Après quelques attaques, ou sonné par un mur, un boss **s'ouvre** :
son point faible prend alors tous les dégâts. Sous 40 % de vie il est furieux : pauses plus courtes, une attaque de plus.

Le gaz ne traverse pas un masque ; une onde se saute ; se cacher derrière quelque chose arrête un jet d'eau ou la sirène.

### La Mère des marais (zone 3), 900 PV

Enracinée : elle se tourne sans marcher. Point faible : le cœur, devant, quand ses côtes s'ouvrent.

| Mouvement | Coup | Comment s'en sortir |
|---|---|---|
| `fauche` | grand revers, 9 m, à 1,25 s | reculer |
| `ecrase` | poing au sol (3,4 m), puis trois files de racines jusqu'à 38 m | se placer entre deux files |
| `souffle` | spores balayées sur 76°, 24 m, gaz | masque, ou courir dans son dos |
| `poches` | nuage de gaz jusqu'à 17 m | lui infliger 60 dégâts avant 2,2 s : l'attaque avorte et elle s'ouvre |
| `cri` (furieuse) | onde de racines, 28 m | sauter |

### Le Décontamineur (zone 3), 520 PV

Point faible : le hublot de sa cuve, dans son dos, toujours exposé ; ouvert, tout passe.

| Mouvement | Coup | Comment s'en sortir |
|---|---|---|
| `jet` | lance d'acide balayée sur 84°, 9,5 m | passer derrière lui |
| `griffes` | deux coups, 0,8 s et 1,35 s | reculer |
| `ruee_*` | il se jette en avant | s'écarter : il tombe et montre son dos |
| `nuage` | anneau de gaz, 8 m | reculer, ou masque |

### Le Gardien du recrutement, fourgon U-12 (zone 2), 850 PV

Point faible : le moteur, sous le capot, quand il fume.

| Mouvement | Coup | Comment s'en sortir |
|---|---|---|
| `canon` | jet d'eau balayé sur 100°, 23 m | se cacher derrière une épave |
| `derapage` | tour sur lui-même, 6 m | ne pas rester collé |
| `racines` | il se cabre, racines devant lui, puis onde de 13 m | s'écarter, sauter |
| `charge_*` | 12 m/s | mettre un mur ou une épave derrière soi : il cale et s'ouvre |
| `sirene` (furieux) | deux ondes de 26 m | un abri |

### Le Foreur (zone 4), 800 PV

Point faible : le moteur à l'arrière, toujours exposé ; ouvert, tout passe.

| Mouvement | Coup | Comment s'en sortir |
|---|---|---|
| `foreuse` | il mord devant lui, 1,3 s | s'écarter |
| `queue` | balaie les côtés et l'arrière, 7,8 m | reculer dès que la queue se lève |
| `seisme` | foreuse au sol, puis onde de 17 m | sauter |
| `charge_*` | 8,5 m/s | l'attirer contre un pilier de glace : il s'ouvre |
| `eboulis` (furieux) | huit stalactites | sortir des ombres au sol |

Durée mesurée avec un joueur simulé parfait, toujours sur le point faible (pistolet / lance / pied-de-biche) : Mère 46 / 96 /
138 s, Décontamineur 18 / 34 / 40 s, fourgon 35 / 83 / 71 s, Foreur 25 / 53 / 50 s. Un vrai combat sera bien plus long.

## Voir et modifier

```sh
godot --path godot -- --solo --trial 588,634                                 # le vrai combat, armé, sans sauvegarde
godot --path godot -- --offline --at 2318,2338 --look 0,8 --boss            # tout, à la suite
godot --path godot -- --offline --at 2318,2338 --look 0,8 --boss rafale     # un seul mouvement
godot --path godot -- --offline --at 2318,2338 --look 0,8 --boss foreur:seisme   # un autre boss : mere, decontamineur, fourgon, foreur
nice blender -b -t 8 --python art/blender/boss/build.py -- sentinelle       # refaire l'export (ou mere_des_marais, decontamineur, foreur)
nice blender -b -t 8 --python art/blender/boss/fourgon.py                   # le fourgon, en pièces, sans squelette
godot --path godot -- --solo --trial 3392,1444 --look -112,8                 # devant la Mère des marais
godot --path godot -- --solo --trial 584,206                                 # dans la mine du Foreur (à moins de 30 m d'un boss, on apparaît à son étage)
godot --path godot -- --solo --trial 3350,1470 --look -108,3                 # on tombe dans la cave du Décontamineur
scripts/godot_assets.py && godot --headless --path godot --import
```

- `art/blender/boss/` : `sentinelle.py` (poses, mouvements, couleurs), `pose.py` (jambes et visée calculées),
  `art/blender/mouvements/` (enchaînement des poses, courbes : partagé avec la faune). Le `.blend` d'origine n'est jamais modifié.
- `godot/scripts/boss/` : `sentinel_body.gd`, `boss_body.gd` (base des boss à fiche) et `mother_`, `decontaminator_`, `truck_`, `driller_body.gd` ; effets : `boss_fx.gd`, `boss_jet.gd`, `boss_roots.gd`, `boss_icefall.gd` ; `arena_gates.gd`, `boss_demo.gd` ; `godot/scripts/animation/sheet_moves.gd` joue la fiche des mouvements.

## À prévoir

- Décider si la Sentinelle a besoin d'autres attaques (trois aujourd'hui).
- Le fourgon, la Mère et la Sentinelle laissent chacun un morceau de la Grande Clé (docs/ZONES.md), une seule fois par monde.
- Sons propres aux armes des survivants (le pistolet emprunte celui du robot).
