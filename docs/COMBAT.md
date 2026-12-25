# Combat : vie, dégâts et types de dégâts

> Base de tout le combat (T081). Premier usage : la Sentinelle ([BOSS.md](BOSS.md)). La faune et l'armure viendront ensuite.
> Valeurs provisoires, à équilibrer en jouant ; elles vivent dans `data/items.txt`, pas dans le code.

## 1. La vie : tout part de 100 PV

- Un **survivant a 100 PV** (`kSurvivorHealth`, `server/src/Vitals.hpp`). Le HUD les montre en % : 1 PV = 1 %.
- Tout le reste est un **multiple** de cette base : un oiseau en a 10, un loup 80, un sanglier 120, un boss de zone
  500 à 800. On équilibre en touchant aux dégâts et aux PV des créatures, jamais à ceux du survivant.
- À 0 PV, le survivant meurt et lâche son sac (T052).

## 2. Les quatre types de dégâts

| Type | Clé | Armes | Contre qui |
|---|---|---|---|
| Contondant | `blunt` | poing, pied-de-biche, torche | efficace contre les **robots** (gardiens d'Odyssée) |
| Tranchant | `slash` | haches, couteau | efficace contre la faune et les créatures de Gaïa, faible contre les robots |
| Perçant | `pierce` | pioches, lance, arc, arbalète | polyvalent ; le seul à distance qui reste silencieux |
| Balle | `bullet` | pistolet, fusil à pompe | gros dégâts, munitions rares ; le bruit attire les créatures |

Chaque créature aura une résistance par type, en % (négative = faiblesse). Dégâts reçus :
`dégâts × (1 − résistance du type) × (1 − armure)`, au moins 1.

## 3. Les armes et les outils

| Objet | Type | Dégâts | Portée | Coups/s | Munition |
|---|---|---|---|---|---|
| Poing (main vide) | contondant | 5 | 1,5 m | 2 | — |
| Hache de pierre | tranchant | 12 | 2 m | 1,2 | — |
| Hache de métal | tranchant | 20 | 2 m | 1,3 | — |
| Pioche de pierre | perçant | 10 | 2 m | 1 | — |
| Pioche de métal | perçant | 16 | 2 m | 1 | — |
| Pied-de-biche | contondant | 16 | 2 m | 1,3 | — |
| Torche | contondant (+ feu plus tard) | 6 | 1,8 m | 1,5 | — |
| Couteau | tranchant | 10 | 1,6 m | 2,5 | — |
| Lance | perçant | 18 | 2,8 m | 1 | — |
| Arc | perçant | 22 | 40 m | 0,8 | flèche |
| Arbalète | perçant | 40 | 50 m | 0,4 | flèche |
| Pistolet | balle | 30 | 60 m | 2 | munitions de pistolet |
| Fusil à pompe | balle | 8 × 8 plombs | 15 m | 0,8 | cartouches de fusil |

- **Le marteau ne frappe pas** : il sert à construire. En main, comme la lampe, les jumelles ou le GPS, on frappe
  comme avec le poing.
- Les dégâts sont portés par l'arme ; la munition est seulement consommée à chaque tir.
- Dans `items.txt`, la cadence s'écrit en délai entre deux coups (`cooldown = 0.8`, en secondes).

**Recharger.** Une arme à distance a un chargeur (`magazine`, en tirs) et une durée de rechargement (`reload`) :

| Arme | Tirs | Rechargement | Geste |
|---|---|---|---|
| Arc | 1 | 1 s | on encoche la flèche suivante |
| Arbalète | 1 | 2,2 s | on tire la corde jusqu'à la noix, puis on pose la flèche |
| Pistolet (revolver) | 6 | 2,4 s | le barillet bascule, se vide, on y glisse les balles |
| Fusil à pompe | 5 | 3 s | on pousse les cartouches dans le magasin, puis un coup de pompe |

- L'arme se recharge seule quand elle est vide ; **R** recharge avant. On ne tire pas pendant ce temps.
- Changer d'objet interrompt le rechargement : il est à refaire en entier.
- Les munitions restent dans le sac jusqu'au tir : rien ne se perd en rangeant une arme à moitié vide.
- Le serveur décide (`Magazines.hpp`) ; le client cale le geste sur la durée annoncée (`WeaponReload`).

## 4. Reste à faire

- Créatures (`data/creatures.txt`) : PV, dégâts, résistances par type, comportement, butin.
- Coups des joueurs contre les créatures (fait contre les boss : portée, délai, ligne de tir, munitions).
- Armure (objets « equipment », % de réduction).
- Armes à ajouter : une arme contondante à distance (fronde ?) et une lourde au corps à corps (masse ?).
