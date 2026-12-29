# Format des fichiers de données

Les objets (`data/items.txt`), les recettes (`data/recipes.txt`) et les ressources récoltables
(`data/resources.txt`) sont décrits dans des fichiers texte, éditables à la main sans programmer. Le
serveur et le client (Godot) les lisent avec le même code (`shared/src/data/`, classes
`odyssee::data::Catalog` et `odyssee::data::ResourceCatalog`).

## Syntaxe

```ini
# Une ligne qui commence par # est un commentaire.
[item stone_axe]
name = Hache de pierre
stack = 1
category = tool
```

- Un **bloc** commence par un en-tête `[type identifiant]` : `item` dans `items.txt`, `recipe`
  dans `recipes.txt`, `resource` dans `resources.txt`. Il continue jusqu'à l'en-tête suivant.
- Chaque ligne du bloc est `clé = valeur` ; les espaces autour de la clé et de la valeur sont
  ignorés. Une valeur vide est une erreur.
- Lignes vides et commentaires `#` (en début de ligne seulement) sont ignorés : un `#` dans une
  valeur fait partie de la valeur.
- **Identifiants** (`stone_axe`) : minuscules sans accent, chiffres et `_`, commençant par une
  lettre, 48 caractères au plus. Ils sont la référence stable (sauvegardes, recettes, client) :
  ne plus les changer une fois utilisés. Les noms affichés, eux, peuvent changer librement.
- Fichier en UTF-8 (BOM toléré), fins de ligne Unix ou Windows, 1024 octets max par ligne.
- Clé inconnue, clé répétée (sauf `input` et `tool`) ou clé obligatoire absente : erreur.

## Objets (`items.txt`)

| Clé | Obligatoire | Valeur |
|---|---|---|
| `name` | oui | nom affiché, en français |
| `stack` | oui | taille de pile maximale, 1 à 9999 |
| `category` | oui | `resource`, `tool`, `weapon`, `ammo`, `station`, `consumable`, `equipment` |
| `model` | non | modèle 3D, relatif à `art/exports/`, sans extension : `outils/hache_pierre` |
| `eat` | non | consommable ou équipement : faim rendue, en points de % (0 à 100) |
| `drink` | non | consommable ou équipement : soif rendue, en points de % (0 à 100) |
| `heal` | non | consommable ou équipement : vie rendue, en points de % (0 à 100) |
| `hurt` | non | consommable ou équipement : vie perdue (cru, sale), en points de % (0 à 100) ; ne tue pas |
| `warmth` | non | vêtement porté dans le sac : °C gagnés, 0 à 40 (le plus chaud seul compte) |
| `mask` | non | `1` : masque à gaz |
| `filter` | non | cartouche filtrante : ce qu'elle rend au masque, en % (0 à 100) |
| `leaves` | non | récipient (`stack = 1`) : l'objet qui reste une fois consommé |
| `fill` | non | récipient (`stack = 1`) : l'objet qu'il devient, rempli face à l'eau |

Coup d'un outil ou d'une arme (`tool` ou `weapon` seulement ; voir [COMBAT.md](COMBAT.md)). Facultatif : sans
coup, l'objet frappe comme le poing. Les quatre premières clés vont ensemble.

| Clé | Valeur |
|---|---|
| `damage` | PV retirés par coup (le survivant en a 100), 1 à 1000 |
| `damage_type` | `blunt` (contondant), `slash` (tranchant), `pierce` (perçant), `bullet` (balle) |
| `reach` | portée en mètres, 0.1 à 100, deux décimales au plus (`2.5`) |
| `cooldown` | délai entre deux coups en secondes, 0.05 à 10 (`0.8`) |
| `pellets` | projectiles par tir, 1 à 16 (1 par défaut ; fusil à pompe : 8) |
| `ammo` | munition consommée à chaque tir : identifiant d'un objet `ammo` du fichier |
| `magazine` | tirs avant de recharger, 1 à 50 ; demande `reload` et `ammo` (absent : jamais à recharger) |
| `reload` | durée du rechargement, en secondes (0.05 à 10) |

Chaque objet reçoit au chargement un indice compact (`ItemId`) dans l'ordre du fichier : c'est cet
indice qui circule dans la simulation, jamais d'une partie à l'autre (utiliser l'identifiant texte
pour tout ce qui est sauvegardé).

## Recettes (`recipes.txt`)

```ini
[recipe stone_axe]
station = hand
input = stick 1
input = stone 2
output = stone_axe 1
ticks = 100
```

| Clé | Obligatoire | Valeur |
|---|---|---|
| `station` | oui | `hand` (partout), `workbench` (établi), `forge`, `campfire` (feu de camp) |
| `input` | oui, 1 à 8 fois | ingrédient `identifiant quantité`, une ligne par objet différent |
| `output` | oui | résultat `identifiant quantité` (au plus la pile max de l'objet) |
| `milestone` | non | étape de la trame que la fabrication fait franchir au groupe (`quest::keyOf`) ; l'objet ne va alors dans aucun sac, et la recette attend les étapes qui la précèdent |
| `ticks` | oui | durée de fabrication, 1 à 12000 (20 ticks = 1 s) |

Les objets cités doivent exister dans `items.txt`. Quantités de 1 à 9999.

## Ressources récoltables (`resources.txt`)

```ini
[resource tree]
name = Arbre
shape = tree
item = wood_log 1
hits = 4
hit_ticks = 60
tool = stone_axe 8 30
tool = metal_axe 10 15
regrow = 6000
abundance = 45
```

| Clé | Obligatoire | Valeur |
|---|---|---|
| `name` | oui | nom affiché, en français |
| `shape` | oui | forme provisoire tant qu'il n'y a pas de modèle : `tree`, `rock`, `bush`, `vein` |
| `item` | oui | objet gagné à **chaque coup à la main**, `identifiant quantité` (au plus la pile max de l'objet) |
| `hits` | oui | coups avant épuisement, quel que soit l'outil, 1 à 1000 |
| `hit_ticks` | oui | ticks entre deux coups **à la main**, 1 à 200 (20 ticks = 1 s) |
| `tool` | non, 0 à 8 fois | outil qui fait mieux que la main, `identifiant total ticks` : objet de catégorie `tool`, quantité donnée par la ressource **entière** (de `hits` à `hits` × pile max), ticks entre deux coups (1 à 200) |
| `bonus` | non, 0 à 8 fois | butin en plus, `identifiant quantité chance` : objet, quantité (au plus sa pile max), chance en % (entier de 1 à 100) |
| `hand` | non | `yes` (défaut) ou `no` : récoltable sans outil ? `no` exige au moins un `tool` |
| `regrow` | oui | ticks avant que la ressource épuisée repousse, entière, 1 à 1 728 000 (24 h) |
| `abundance` | oui | poids relatif au placement automatique, 0 à 1000 (0 : jamais placée d'office) |

**Règle de récolte** : `hits` coups épuisent la ressource, jusqu'à sa repousse. À la main (ou avec un outil
non cité), chaque coup rapporte `item`, toutes les `hit_ticks` ; impossible si `hand = no`, et ces deux valeurs
sont alors sans effet. Un outil cité a son propre total et sa propre cadence. Durée d'une ressource entière :
`hits` × ticks entre deux coups. Dans l'exemple : 4 bûches en 12 s à la main, 8 en 6 s à la hache de pierre,
10 en 3 s à la hache de métal.

Si le total ne se divise pas par `hits`, le reste tombe sur les derniers coups (10 en 4 coups : 2, 2, 3, 3).
Ce sont les mêmes coups pour tous les outils : une ressource entamée avec un outil et finie avec un autre
donne toujours une quantité comprise entre leurs deux totaux. Rien de plus n'est gardé dans la sauvegarde que
les coups restants ; si `hits` baisse, une ancienne sauvegarde est ramenée au nouveau maximum.

**Bonus** : le serveur les tire une seule fois, au coup qui vide la ressource, chacun séparément, quel que
soit l'outil. La graine change à chaque démarrage du serveur ; les tests la fixent (`GameWorld::seedLoot`).

Chaque type reçoit un indice compact dans l'ordre du fichier (128 types au plus) : il circule sur le
réseau, client et serveur doivent donc avoir le même fichier. Le serveur lit `data/` du dossier
courant (ou `--data dossier`) ; sans `resources.txt`, le monde n'a pas de ressources.

## Animaux (`creatures.txt`, T103)

`[creature clé]`, 16 au plus. L'ordre du fichier est leur numéro sur le réseau : ajouter à la fin.

| Champ | Contenu |
|---|---|
| `name`, `model` | nom affiché ; modèle dans `art/exports/faune/` (sans extension) |
| `temper` | `timid`, `fierce`, `hunter` ou `bird` (voir [FAUNE.md](FAUNE.md)) |
| `health` | PV |
| `weak`, `resist` | `type %`, répétables : faiblesse, résistance ([COMBAT.md](COMBAT.md)) |
| `group`, `roam` | taille du troupeau, de tant à tant ; rayon du territoire (m) |
| `sight` | distance (m) où il remarque quelqu'un debout |
| `pace` | marche, trot, course (m/s) ; oiseau : au sol, en planant, en vol |
| `body` | rayon et hauteur de ce qu'on touche (m) |
| `attack` | dégâts, portée (m), durée et instant du coup (s) ; absent : il n'attaque pas |
| `flight` | oiseaux : hauteur (m), durée du décollage et de l'atterrissage (s) |
| `carve`, `loot`, `skin` | coups pour le dépecer ; `objet quantité`, la moitié sans lame ; `objet quantité`, avec une lame seulement |

Un test vérifie que les durées collent aux animations exportées.

## Histoire (`story.txt`, T049)

Le récit lui-même est dans [HISTOIRE.md](HISTOIRE.md) ; ce fichier en est la version lue par le jeu. Quatre
sortes de blocs :

| Bloc | Clés |
|---|---|
| `[intro capsule]` | `line` (répétée) : l'écran du réveil ; `{capsule}` est remplacé par la capsule du survivant |
| `[survivor clé]` | `name`, `capsule`, `memory` (répétée : bribes de mémoire au réveil), et facultatives `specialty` et `skill` (spécialité et ce qu'elle apporte, montrées au choix du survivant). **Avant** les indices |
| `[step clé]` | `number` (1 à 8), `text` : phrase du journal quand l'étape du fil est comprise |
| `[clue clé]` | `support` (`letter` : scanné par le bracelet ; `data` : clé USB ou terminal branché, voir [BRACELET.md](BRACELET.md)), `date` (`AAAA`, `AAAA-MM` ou `AAAA-MM-JJ` : sa place sur la frise), `zone` (1 à 5), `step` (1 à 8), `reveals` (`yes` par défaut, `no` : pressentiment), `title`, `text` (répétée), `at` (« est sud » ou « est sud haut », en mètres entiers depuis le marqueur `place`), `place` (facultatif : identifiant d'un marqueur de la carte, lieu, meuble, mécanisme ou boss ; sans lui, le point d'apparition) ; l'indice est posé au sol, juste sous cette hauteur ; indice personnel : `owner` (clé d'un survivant), `memory` et `generic` (répétées) |

Les clés des indices et des survivants ne changent plus une fois en jeu : le journal et les survivants sont
sauvegardés par clé. Client et serveur lisent le même fichier (sur le réseau, un indice circule par son rang).

## Erreurs

Au premier problème, le chargement s'arrête et donne le fichier, la ligne et la raison, en
français : `recipes.txt:42 : objet inconnu « stone_ax » (absent de items.txt)`. Aucune donnée
invalide n'est devinée ni corrigée : à charger les données, le serveur devra refuser de démarrer.
