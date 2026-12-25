# Boss

Mouvements, durées et instants des coups. Les valeurs viennent de `art/blender/boss/<boss>.py`, qui les écrit
dans `art/exports/boss/<boss>.json` : en cas d'écart, c'est le script qui a raison.

État : **la Sentinelle se combat**. Le serveur la fait vivre (`server/src/boss/`) : réveil, déplacements, choix des
attaques, dégâts, mort. Le client ne fait que montrer. Les autres boss des zones 2 à 4 sont **dans leur arène mais ne
se battent pas encore** : le serveur les pose (`WaitingBoss`), on ne les traverse pas, rien ne les blesse. Le Cœur
originel et la Tisseuse ne sont que modélisés.

## Les arènes

Chaque boss a la sienne, pour qu'on ne le traîne pas à travers la carte et qu'il ne se coince pas. Le décor est
fait ; **la fermeture reste à faire**, avec les combats.

| Boss | Arène | Comment elle se fermera |
|---|---|---|
| Fourgon U-12 (`gardien_recrutement`) | place du centre de recrutement (2025, 1300), close de barrières, une ouverture sur chaque rue | les barrières tombent en travers des trois rues |
| La Mère des marais (`mere_des_marais`), 12,5 m | clairière des serres (3412, 1452), cercle de racines de 43 m, une brèche à l'ouest ; elle est enracinée | les racines et les ronces poussent dans la brèche |
| Le Décontamineur (`decontamineur`), mini-boss | cave sous une serre au plancher pourri (3351, 1470) : on tombe chez lui | la sortie de l'escalier s'ouvre à sa mort |
| La Sentinelle (`sentinelle_portes`) | plateau devant la Grande Porte (588, 610), murs pare-balles pour s'abriter, anneau de blizzard | le blizzard se referme |
| Le Foreur (`foreur`), mini-boss | mine de glace (`grotte_07`, entrée en 610, 210) : tunnel, grande salle, quatre piliers de glace qui l'arrêtent | le tunnel s'éboule derrière les joueurs |

Règles communes : on peut entrer pendant le combat, pas sortir ; si tout le monde meurt, l'arène se rouvre et le boss
se répare. Chaque fermeture aura son animation et ses sons.

Code : `tools/worldgen/odyssee_world/arenas.py` (racines, place, Grande Porte), `cave_shapes.mine` dans
`world_layout.json`, `cellar_view.gd` et `mood/snow_air.gd` côté client. `tests/test_world_access.cpp` vérifie, avec un
joueur simulé, qu'on atteint chaque arène à pied.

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

## Voir et modifier

```sh
godot --path godot -- --solo --trial 588,634                                 # le vrai combat, armé, sans sauvegarde
godot --path godot -- --offline --at 2318,2338 --look 0,8 --boss            # tout, à la suite
godot --path godot -- --offline --at 2318,2338 --look 0,8 --boss rafale     # un seul mouvement
nice blender -b -t 8 --python art/blender/boss/build.py -- sentinelle       # refaire l'export (ou mere_des_marais, decontamineur, foreur)
nice blender -b -t 8 --python art/blender/boss/fourgon.py                   # le fourgon, en pièces, sans squelette
godot --path godot -- --solo --trial 3392,1444 --look -112,8                 # devant la Mère des marais
godot --path godot -- --solo --trial 624,212 --look 100,3                    # devant la mine du Foreur
godot --path godot -- --solo --trial 3350,1470 --look -108,3                 # on tombe dans la cave du Décontamineur
scripts/godot_assets.py && godot --headless --path godot --import
```

- `art/blender/boss/` : `sentinelle.py` (poses, mouvements, couleurs), `pose.py` (jambes et visée calculées),
  `art/blender/mouvements/` (enchaînement des poses, courbes : partagé avec la faune). Le `.blend` d'origine n'est jamais modifié.
- `godot/scripts/boss/` : `sentinel_body.gd` (corps, sons, lumières), `boss_fx.gd`, `boss_demo.gd` ; `godot/scripts/animation/sheet_moves.gd` joue la fiche des mouvements.

## À prévoir

- Fermer les arènes, avec leurs effets d'apparition (ronces qui poussent, éboulement, barrières), et faire combattre les quatre autres boss.
- Butin définitif : la Clé de Porte (docs/ZONES.md). Garder la victoire dans la sauvegarde.
- Sons propres aux armes des survivants (le pistolet emprunte celui du robot).
