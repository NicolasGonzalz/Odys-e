# Systèmes de jeu en détail

> **Statut : brouillon (T069).** Complète [VISION.md](VISION.md) (la vue d'ensemble) : ici, comment chaque système
> fonctionne. Les chiffres (vitesses, durées, touches) sont **provisoires** et seront réglés en jouant.
> Voir aussi [MODES.md](MODES.md) (solo, coop, serveur) et [NETWORK.md](NETWORK.md).

Rappel technique : le serveur est **autoritaire**. Tout ce qui change le monde (fabriquer, explorer, sauvegarder)
est décidé par lui ; le client affiche et envoie des intentions. Les menus et la carte sont du client (Godot),
leur contenu vient du serveur.

## 1. Déplacement : marche et course

| Action | Touche | Règle |
|---|---|---|
| Marcher | ZQSD / WASD | Par défaut. Ne coûte rien. ~3,5 m/s |
| Courir | Maj (maintenue) | ~6 m/s. Consomme de l'**endurance** ; impossible quand elle est vide |
| Sauter | Espace | Coûte un peu d'endurance |

- L'endurance remonte dès qu'on ne court plus (plus vite à l'arrêt qu'en marchant). Elle est partagée avec le
  combat (frapper, bloquer, esquiver) : courir avant un combat se paie.
- Le mouvement est calculé par **`shared/sim`**, à l'identique sur le client et le serveur (prédiction puis
  réconciliation). « Courir » est un simple drapeau dans l'input envoyé au serveur (T024).

### Besoins vitaux (T051)

- **Vie, faim, soif** : simulées par le serveur à chaque tick, montrées par des barres dans le HUD (« Signes vitaux »).
- **HUD** (référence : `art/concepts/ambiances/zone-2-ville-engloutie.jpg`) : le nom de la zone s'affiche 5 s quand on y entre,
  puis seulement bracelet ouvert (Tab) ; le but du moment reste en haut à droite (provisoire, sans suivi). F3 : ligne d'état.
- La faim se vide en ~21 min et la soif en ~14 min de jeu ; **courir** les creuse deux fois plus vite.
- Faim ou soif à zéro : la vie baisse (~3 min pour tout perdre, deux fois plus vite si les deux sont vides).
- Faim et soif au-dessus de 60 % : la vie remonte lentement (~5 min pour la remplir).
- Chiffres provisoires (`server/src/Vitals.hpp`, `VitalsTuning`). Manger et boire : ci-dessous ;
  mort et réapparition : T052.

### Boire et manger (T099)

| | Rend | Coûte |
|---|---|---|
| Eau bue dans ses mains | 10 de soif | 3 PV |
| Gourde d'eau sale | 40 de soif | 12 PV |
| **Gourde d'eau pure** | 60 de soif | rien |
| Petite viande (oiseau, lapin, écureuil) crue / grillée | 8 / 22 de faim | 5 PV / rien |
| Viande de gibier crue / rôtie | 20 / 45 de faim | 8 PV / rien |

- On sort de sa capsule avec une **gourde vide**. Elle se remplit à la rivière, aux lacs et aux marais (E, gourde en
  main, face à l'eau) : c'est de l'**eau sale**. Un **feu de camp** la purifie en 10 s et cuit la viande.
- Pleine ou vide, la gourde est un équipement : on la garde en mourant. On peut en forger d'autres.
- L'eau sale et la viande crue rendent malade mais ne tuent pas : il reste toujours 1 PV.
- Il y a de l'eau partout où le relief passe sous 0 m (`sim::isWaterAhead`, même calcul client et serveur).

## 2. Artisanat : à la main, à l'établi, à la forge

Trois niveaux, chacun ouvre le suivant, et le **feu de camp** à part, pour l'eau et la viande. Pour utiliser un poste, il faut être **à côté** (~3 m).

| Où | Ce qu'on y fait | Exemples |
|---|---|---|
| **À la main** (partout) | Le strict nécessaire pour survivre la première nuit | Bâton, hache et pioche de pierre, lance simple, torche, **établi** |
| **Établi** | Travailler le bois et assembler | Planches (depuis la bûche), arc, flèches, arbalète, coffres, **table de cartographie**, **forge** |
| **Forge** | Fondre et travailler le métal | Lingots (minerai + bois), hache et pioche de métal, pièces des armes à feu |

- Chaînes de matières : **bûche → planches** (établi), **minerai → lingot** (forge), **bâton + pierre → outils de
  pierre** (main). Les munitions d'armes à feu se **trouvent** dans les ruines (rares) ; en fabriquer reste à décider.
- Établi, forge et table de cartographie sont des **objets posés dans le monde** : ils restent (persistance) et,
  en coop, servent à tous.
- **Poser** : poste en main, un aperçu montre où il ira (turquoise s'il tient, rouge sinon) ; clic droit le pose, dans
  un nuage de poussière. **Reprendre** : clic droit tenu une seconde (un coffre doit être vide). **S'en servir** : E.
- **Coffre** : 15 cases en bois, 30 en métal, ouvert à côté du sac ; Maj + clic envoie toute une case de l'autre côté. Il se
  referme quand on s'éloigne à plus de 3 m.
- **Sac de couchage** : E en fait son point de réapparition ; s'il est repris, on réapparaît à l'abri.
- **Pendant la fabrication**, on voit ses mains travailler : elles nouent à la main, elles martèlent à l'établi et à la
  forge. Les autres joueurs voient et entendent le geste.
- Recettes décrites dans des fichiers de données (T046), fabrication validée par le serveur (T047).

### Récolte (T044)

- **Arbres, rochers, buissons de fibres, filons de minerai** : types décrits dans `data/resources.txt`
  (objet gagné, nombre de coups, cadence, effet des outils, bonus, repousse ; format dans [DATA_FORMAT.md](DATA_FORMAT.md)).
- On récolte en **maintenant le clic gauche** (`Primary`) face à une ressource : à **2,5 m** au plus, dans un
  cône de **45°** de part et d'autre du regard (la hauteur du regard ne compte pas). Collé à elle (< 40 cm), le
  cap ne compte plus. Plusieurs à portée : la plus proche.
- **L'outil change la durée et la quantité** ; le nombre de coups, lui, reste le même. Ressource entière :

  | | Main | Outil de pierre | Outil de métal |
  |---|---|---|---|
  | Arbre (hache) | 4 bûches, 12 s | 8 bûches, 6 s | 10 bûches, 3 s |
  | Rocher (pioche) | 5 pierres, 12 s | 10 pierres, 6 s | 15 pierres, 3 s |
  | Filon (pioche) | impossible | 6 minerais, 8 s | 10 minerais, 4 s |

  Un autre outil que ceux indiqués vaut la main. À plusieurs, avec des outils différents, on obtient une
  quantité comprise entre celles des outils utilisés.
- **Butin rare** : en finissant de fouiller un meuble de la ville, on trouve parfois mieux que son contenu
  habituel. Pied-de-biche en quincaillerie (20 % par rayon d'outils), pistolet (15 %) et fusil à pompe (10 %)
  dans les casiers d'armes, pistolet (4 %) dans les casiers à munitions. Tout s'ouvre à la main ; le
  pied-de-biche ouvre les casiers et les caisses de matériel deux fois plus vite. Chaque meuble se remplit au
  bout de 30 min et redonne alors sa chance.
- Après son dernier coup, la ressource est **épuisée** (affichée pâle) et **repousse** entière au bout de
  `regrow` ticks (5 min pour un arbre). Pas de repousse partielle : entamée, elle le reste.
- Le serveur décide de tout (portée, cadence, gain) ; le client ne fait que montrer. Le gain va dans
  l'**inventaire** (T045) ; plein, le reste est perdu (le butin rare passe en premier).
- **Placement provisoire** : tant que la carte n'a pas de marqueurs de ressources (T038), le serveur les tire
  au hasard **avec une graine fixe** (toujours les mêmes) : ~160 entre 15 et 130 m du point d'apparition, sur
  le relief à découvert (ni trou, ni mur, ni toit, pente douce), 4 m d'écart au moins ; sans carte, une
  douzaine autour du point d'apparition.
### Inventaire (T045)

- 25 cases ; les 5 premières sont la **barre d'outils** (touches 1 à 5 du HUD). Piles limitées par objet
  (`stack` dans `data/items.txt`).
- Tenu par le serveur seul : récolte et artisanat y ajoutent, le joueur ne fait que réorganiser
  (déplacer une case : échange, ou regroupement d'une même pile).
- **Bracelet de stase** (voir [BRACELET.md](BRACELET.md)) : l'inventaire, l'artisanat, le journal et la carte
  s'affichent sur le bracelet du survivant, qu'il lève au poignet ; le temps continue. Les écrans ci-dessous
  (T048) en deviennent les onglets **Sac** et **Fabrication**.
- **Écran d'inventaire** (Tab) : les 20 cases du sac, la barre d'outils, et la fiche de l'objet
  survolé. On glisse un objet sur une autre case pour le déplacer (échange ou regroupement).
  **Écran d'artisanat** (C) : recettes, ingrédients, durée, bouton Fabriquer. Ces deux écrans
  ne mettent jamais le jeu en pause : on peut continuer à marcher.

### Outil tenu, artisanat, nourriture (T047)

- **Touches 1 à 5** : la case tenue de la barre d'outils part dans chaque input. Un **outil** tenu (hache,
  pioche) récolte plus vite et davantage ; sinon, mains nues (filon impossible). Voir § Récolte.
- **E** : mange ou boit ce qu'on tient (`eat`, `drink`, `heal`, `hurt` dans `data/items.txt`), une fois par appui ;
  sinon, face à l'eau, remplit la gourde ou boit dans ses mains.
- **Sac plein** : ce qui ne tient pas (récolte, fabrication) tombe au sol dans un sac, au lieu d'être perdu.
- **Artisanat** : le joueur demande une recette ; le serveur vérifie poste et ingrédients, les prend au
  début, et ajoute le résultat après `ticks`. Une fabrication à la fois. Le poste doit être
  à moins de 3 m au moment de commencer ; on peut s'éloigner ensuite.

## 3. Carte et exploration

**Pas de mini-carte.** On se repère au paysage, et on consulte une **grande carte plein écran** quand on veut.

- **Ouvrir la carte** : onglet **Carte** du bracelet ([BRACELET.md](BRACELET.md)), raccourci **M** (T075). On la reçoit au réveil
  (carte vierge) ; comme les objets équipés, on la garde à la mort.
- **Au départ, seule la zone de départ (L'Abri) est dessinée.** Le reste est blanc.
- **On explore, puis on reporte** : en marchant, le joueur *mémorise* les régions qu'il traverse et les lieux qu'il
  voit. La carte **ne se met à jour qu'à une table de cartographie** (fabriquée à l'établi, posée dans sa base) :
  rentrer au camp devient un moment fort. Une notification rappelle qu'il y a du nouveau à reporter.
- **Les fragments de carte** : chaque biome a son fragment (plaine, ville, marais, montagne, forêt du Cœur), à
  trouver ou à gagner dans ce biome. Posé sur la table de cartographie, il dessine d'un coup les grandes lignes du
  biome (relief, eau, lieux principaux) ; l'exploration ajoute ensuite les détails. La grande carte s'assemble
  ainsi fragment par fragment, et les emplacements encore vides se voient sur la table.
- **Ce qui se dévoile** : le biome de chaque région (plaine, ville, marais, montagne…), les chemins, les points
  d'intérêt aperçus (ruines, villages, lieux nommés). Ce qu'on n'a pas vu reste blanc.
- **En coop, la carte est commune** : ce qu'un joueur reporte à la table apparaît pour tous. Chacun garde ses
  souvenirs non reportés jusqu'à son passage à une table.
- Sur la carte : sa position, celle des coéquipiers, et (v1) des marqueurs qu'on pose soi-même.
- Molette pour zoomer, clic glissé pour se déplacer, clic sur un lieu pour que la boussole y mène (§ 4).
- Technique : le monde est découpé en chunks de 64 m. Le serveur retient, par joueur, les chunks vus et pas
  encore reportés, et la carte commune (sauvegardée avec le monde). Le client ne dessine que ce qu'on lui envoie.

## 4. GPS : la boussole du bracelet

Intégré au **bracelet de stase** ([BRACELET.md](BRACELET.md)), rechargé au soleil : plus de piles pour lui.

- **Il pointe vers un lieu** : on le choisit sur la grande carte, une flèche en haut de l'écran en donne la direction
  et la distance, jusqu'à ce qu'on arrive (T076).
- **Détecteur** (à faire) : il bipe de plus en plus vite près d'un cocon ou d'un artefact.
- Les **piles** (objet `pile`, dans les ruines) ne servent plus qu'à la lampe torche.

## 5. Menus et sauvegarde

Menu principal : voir [MODES.md](MODES.md) (Solo, Multijoueur, Options, Quitter), avec en solo **Nouvelle partie**
et **Charger une partie**.

**Menu pause** (Échap) :

| Entrée | Solo | Coop |
|---|---|---|
| Reprendre | ✓ | ✓ |
| Options : touches (modifiables), souris, son, image | ✓ | ✓ |
| Sauvegarder | ✓ (manuel + automatique) | automatique, par le serveur |
| Charger une partie | ✓ | hôte seulement, depuis le menu principal |
| Nouvelle partie | ✓ | hôte seulement, depuis le menu principal |
| Quitter vers le menu / quitter le jeu | ✓ (sauvegarde avant de quitter) | ✓ (on se déconnecte, le monde continue) |

- **En solo, la pause arrête vraiment le monde** : le serveur local suspend ses ticks.
- **En coop, le monde continue** pendant qu'on est dans le menu : il n'y a pas de pause à plusieurs.
- Sauvegarde automatique : toutes les ~5 minutes et en quittant. Une sauvegarde = un monde (même format en solo
  et en coop, voir MODES.md), dans la base SQLite du serveur (T053).

**Touches par défaut** (toutes modifiables dans Options) :

| Action | Touche | Action | Touche |
|---|---|---|---|
| Avancer / reculer / côtés | ZQSD (AZERTY) ou WASD (QWERTY) | Inventaire | Tab |
| Courir | Maj | Carte | M |
| Sauter | Espace | Journal d'indices | J |
| Interagir, ramasser | E | Lampe torche | F |
| Attaquer | Clic gauche | Bloquer, viser | Clic droit |
| Esquiver | Ctrl | Pause | Échap |
| Masque à gaz | G | Recharger | R |
| Bracelet (dernier onglet) | Tab | Sac · Fabrication · Histoire · Carte | I · C · J · M |

## 6. Notifications

Messages courts, en haut à droite, qui n'interrompent jamais le jeu : 3 à la fois au maximum, ~4 secondes chacun,
regroupés quand ils se répètent (« +3 Bûche »).

- **Exploration** : nouvelle région découverte, carte à mettre à jour (avec une table proche), nouveau lieu.
- **Objets** : objet ramassé, inventaire plein, recette débloquée, outil presque cassé, pile faible.
- **Coop** : coéquipier connecté ou déconnecté, carte mise à jour par un coéquipier.
- **Survie** : air toxique, filtre presque vide, froid, nuit qui tombe, nouvelle page du carnet.
- **Système** : partie sauvegardée.

## 7. Animations de combat (Blender)

Faites sur les rigs des survivants (T014, T058), en **deux versions** : bras en vue subjective et corps entier
(vu par les autres en coop). Elles sont **visuelles** : le timing qui compte (moment où le coup porte, fenêtre de
blocage) est décidé par la simulation, pour rester juste malgré la latence.

| Arme | Animations |
|---|---|
| Mains nues | Coup de poing, bloquer, esquiver, être touché |
| Hache, pioche, pied de biche (une main) | Frapper (2 variantes), frapper un arbre ou un rocher, bloquer |
| Lance | Estoc, coup large, bloquer |
| Arc | Bander, tirer, ranger la flèche |
| Arbalète | Épauler, tirer, recharger (pied dans l'étrier) |
| Pistolet | Viser, tirer, recharger (barillet) |
| Fusil à pompe | Épauler, tirer, pomper, recharger cartouche par cartouche |

## 8. Le ciel et l'air (T115, T116)

Le serveur décide de tout (`server/src/sky/`, `server/src/survival/`) et sauvegarde l'heure, la météo et l'état de
chaque joueur ; le client montre (`godot/scripts/mood/`).

**L'heure.** Une journée dure 40 minutes de jeu : 25 de jour (6 h à 21 h), 15 de nuit. Un monde neuf commence à 9 h.
La nuit, il fait sombre (torche ou lampe) et plus froid, et les loups et les chiens remarquent les joueurs 1,4 fois plus loin.

**Dormir.** La nuit, E sur son sac de couchage : quand tous les joueurs présents sont couchés, c'est le matin (6 h).
Dormir creuse : 20 % de faim et de soif en moins, sans jamais descendre sous 10 %. Se lever, c'est s'éloigner. Le jour, le
sac fixe seulement le point de retour.

**La météo.** Ciel clair, nuageux, pluie, orage, brouillard, de 3 à 14 minutes chacun. Au Site des Portes, la pluie
tombe en neige et l'orage devient blizzard.

**Le froid.** La température *ressentie* s'affiche sous 8 °C : en dessous, la jauge de chaleur descend ; vide, la vie part.

| Ce qui compte | Effet |
|---|---|
| Zone : plaine 18 °C, ville 16, marais 14, Cœur 17, Site des Portes −10 ; et l'altitude | base |
| Heure | +3 °C à 13 h, −9 °C à 1 h |
| Pluie · orage (dehors) | −5 °C · −9 °C |
| Sous un toit · sous terre | +5 °C · jamais moins de 12 °C |
| Feu de camp ou forge à moins de 5 m | +25 °C, et on se réchauffe deux fois et demie plus vite |
| Manteau de fourrure (4 peaux, 2 cordes, à l'établi) | +16 °C : de quoi tenir le jour au Site des Portes, pas la nuit |
| Dans l'eau jusqu'aux genoux | −8 °C |

**Le gaz.** Les Terres noyées ont un air chargé : supportable en bordure (la toxine plafonne à 45 % et ne tue
pas, mais empêche de guérir au-delà de 30 %), mortel dans les nuages violets et les spores jaunes. Air pur : la toxine s'en va.

**Le masque à gaz** (G) : rien ne passe tant que la cartouche tient, 3 minutes dans un nuage, 12 en bordure ;
elle ne s'use qu'en air toxique, et la suivante se visse toute seule. Masque : 3 tissus, 1 lingot, 1 corde.
Cartouche : 3 charbons, 1 tissu (le charbon se fait au feu de camp) ; on en trouve aussi en pharmacie et dans les
bunkers. Il se garde à la mort, comme l'équipement, et se voit sur le visage des autres joueurs.

**À l'écran.** Les jauges de chaleur, de toxine et de filtre n'apparaissent que lorsqu'elles comptent ; givre aux bords
de la vue, voile vert, hublots du masque et leur buée. On s'entend respirer, tousser, claquer des dents. L'onglet Survie
du bracelet donne l'heure, le temps, la température et toutes les jauges.

## Reste à décider

- Vitesses, coûts d'endurance et durées exactes (en jouant).
- Recettes chiffrées (T046) et fabrication des munitions.
- Rayon dans lequel on « mémorise » une région, et ce qu'on voit d'un point haut.
- Coffres et stockage partagé en coop.
