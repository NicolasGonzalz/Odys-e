# Boss

Mouvements, durées et instants des coups. Les valeurs viennent de `art/blender/boss/<boss>.py`, qui les écrit
dans `art/exports/boss/<boss>.json` : en cas d'écart, c'est le script qui a raison.

État : la Sentinelle est animée et sonorisée. **Aucun boss n'attaque encore** : l'IA, les PV et les dégâts seront
décidés par le serveur (comme tout le reste), qui reprendra ces instants.

## La Sentinelle des Portes (zone 4)

Neuf mètres, lente. Principe : chaque attaque **s'annonce longtemps, frappe vite, puis laisse une ouverture**.

| Mouvement | Annonce | Coup | Ouverture | Comment s'en sortir |
|---|---|---|---|---|
| Rafale (`rafale`) | 1,3 s : les tubes tournent à vide et sifflent | 3 s de tir, de sa droite à sa gauche | 1,5 s | se mettre à couvert, ou courir dans le sens inverse du balayage |
| Coup de bouclier (`coup_bouclier`) | 1,5 s : le bouclier monte au-dessus de l'épaule | onde de choc au sol, 14 m | 0,8 s bouclier planté, puis 1,3 s | reculer, sauter l'onde, puis frapper |
| Charge (`charge_elan`, `charge`, `charge_choc`) | 1,5 s : alarme, recul, le pied racle | course à 7,5 m/s derrière le bouclier | 1,8 s après le choc | s'écarter au dernier moment |
| Balayage (`balayage`) | 1 s : l'œil rougit | 3,5 s de faisceau, 120° | 1,5 s | se cacher : vu, on est la prochaine cible |
| Surchauffe (`surchauffe_*`) | alarme, elle se cabre | aucun | tant qu'elle dure : **réacteur ouvert, point faible** | c'est le moment d'attaquer |

Autres : `eteinte` (avant le combat), `reveil` (6 s), `repos`, `marche` (2,2 m/s), `touchee`, `mort` (7 s).

## Voir et modifier

```sh
godot --path godot -- --offline --at 2318,2338 --look 0,8 --boss            # tout, à la suite
godot --path godot -- --offline --at 2318,2338 --look 0,8 --boss rafale     # un seul mouvement
nice blender -b -t 8 --python art/blender/boss/build.py -- sentinelle       # refaire l'export
scripts/godot_assets.py && godot --headless --path godot --import
```

- `art/blender/boss/` : `sentinelle.py` (poses, mouvements, couleurs), `pose.py` (jambes et visée calculées),
  `clip.py` (enchaînement des poses). Le `.blend` d'origine n'est jamais modifié.
- `godot/scripts/boss/` : `sentinel_body.gd` (corps, sons, lumières), `boss_moves.gd`, `boss_fx.gd`, `boss_demo.gd`.

## À prévoir

- L'arène de la Sentinelle (`588, 750`) est sur une pente de 60 m de dénivelé : il faut l'aplanir en faisant la zone 4.
