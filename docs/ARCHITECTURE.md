# Architecture technique

## Vue d'ensemble

```
┌──────────────────────────┐        UDP         ┌────────────────────────────────┐
│          Client          │  inputs (tick n)   │        Serveur autoritaire     │
│ ─ entrée joueur          │ ─────────────────▶ │ ─ boucle à pas fixe (20 Hz)    │
│ ─ prédiction locale      │                    │ ─ validation des inputs        │
│ ─ réconciliation         │  snapshots/deltas  │ ─ simulation du monde (ECS)    │
│ ─ interpolation entités  │ ◀───────────────── │ ─ intérêt (AOI) par chunk      │
│ ─ rendu raylib           │                    │ ─ persistance (SQLite)         │
└────────────┬─────────────┘                    └───────────────┬────────────────┘
             │                                                  │
             └──────────────►  shared/  ◄───────────────────────┘
                  protocole · sérialisation · simulation déterministe · données de jeu
```

## Principes

1. **Le serveur fait autorité.** Le client n'envoie que des *intentions* (inputs) ; il ne décide jamais de l'état du monde.
   Toute donnée reçue du réseau est considérée comme hostile et validée.
2. **Simulation partagée.** Le code qui fait avancer un joueur (mouvement, collisions) vit dans `shared/` et est exécuté
   à l'identique côté client (prédiction) et côté serveur (vérité). C'est ce qui rend la réconciliation possible.
3. **Pas de temps fixe.** La simulation avance par ticks discrets de durée constante ; le rendu est découplé et interpole.
4. **Données plutôt que code.** Objets, recettes, ressources et biomes sont décrits dans des fichiers de données,
   chargés au démarrage, pas codés en dur.
5. **Serveur headless.** Le serveur ne dépend d'aucune bibliothèque graphique et tourne sur une machine sans écran.

## Modules

### `shared/` — bibliothèque commune
| Module | Rôle |
|---|---|
| `core/` | Configuration (tick rate, ports), types de base, logging |
| `net/` | Sérialisation binaire (`ByteWriter`/`ByteReader`), définition des messages, couche transport UDP |
| `sim/` | Simulation déterministe : mouvement du joueur, collisions, physique simple |
| `world/` | Chunks, chargement de la carte exportée (heightmap, collisions, points d'intérêt) |
| `game/` | Définitions de données : objets, recettes, ressources |

### `server/`
- **Boucle de jeu** : `recevoir → appliquer inputs → simuler → construire snapshots → envoyer`, à chaque tick.
- **Gestion des sessions** : handshake, version du protocole, timeouts, déconnexion.
- **ECS** (maison, `server/src/ecs/`, [ADR 0004](adr/0004-ecs-maison.md)) : entités (joueurs, ressources,
  créatures, objets au sol) stockées en composants contigus ; les systèmes sont des fonctions appelées
  dans un ordre fixe à chaque tick. Les joueurs ont `PlayerControl` et `Motion` (T043) ; les ressources
  récoltables, `ResourceNode`, `Placement` et `NetworkEntity` (`server/src/resources/`, T044).
- **Area of Interest** : chaque joueur ne reçoit que les entités des chunks proches de lui.
- **Persistance** (T053) : sauvegarde toutes les 5 minutes et à l'arrêt, dans une base SQLite (`--save`,
  défaut `odyssee_monde.sqlite`), reprise au démarrage. Elle garde les joueurs (retrouvés par leur nom, même
  déconnectés), leur inventaire, leurs besoins et leur point de repos, l'état des ressources et les sacs au sol
  (`server/src/persistence/`). Chaque écriture remplace la précédente en une transaction. Si la carte a changé,
  les joueurs repartent du point d'apparition avec leur inventaire. À venir : chunks modifiés uniquement,
  écriture dans un fil à part si elle devient lente.

### `client/`
- **Réseau** : envoi des inputs horodatés par tick, réception des snapshots.
- **Prédiction & réconciliation** : le joueur local est simulé immédiatement ; à la réception d'un état serveur,
  on corrige puis on rejoue les inputs non encore confirmés.
- **Interpolation** : les autres entités sont affichées légèrement dans le passé (~100 ms) entre deux snapshots.
- **Rendu** : raylib, maillages de chunks générés côté client, UI d'inventaire/artisanat.

## Pipeline de la carte (monde fait main)

Le serveur ne dépend d'aucun moteur ; il a pourtant besoin de connaître la carte. La carte a donc **une seule source**,
le plan de `tools/worldgen/` (relief, lieux, blockout, dispersion), et un format dérivé lu par tout le monde.

```
tools/worldgen/world_layout.json ─┐
elements.json, scatter_rules.json ┼─▶ generate_terrain.py + export_world.py ─▶ fichier monde
Blender (modèles, art/exports) ───┘                                          (relief, cases percées,
                                                                               volumes de collision,
                                                                               marqueurs de gameplay)
                                          ┌──────────────────────────────────────────┤
                                          ▼                                          ▼
                          serveur : collisions, spawns              client Godot : terrain en chunks,
                                                                     blocs, décors (modèles Blender)
```

Les **marqueurs** (spawn, lieux, ressources, indices, arènes de boss, passages de zone) portent les données
de gameplay. Le serveur charge le fichier au démarrage ; le client Godot construit son terrain et ses
collisions de rendu à partir du **même** fichier, et vérifie son empreinte à la connexion. Son format est
décrit dans [WORLD_FORMAT.md](WORLD_FORMAT.md).

## Rendu & performances (client)

**Objectif : 60 FPS sur un PC moyen**, avec des préréglages graphiques (bas / moyen / haut / ultra) pour les portables.

**Images au loin** (`godot/scripts/impostor_studio.gd`) : au chargement, chaque grand modèle du décor (arbre, immeuble) est
photographié sous 8 angles, couleurs et normales. Au-delà de 125 m, le jeu dessine cette image plate, tournée vers le
joueur, à la place du modèle. Godot ne dessine déjà que ce qui est dans le champ de vision, par carrés de 96 m.

| Technique | Rôle |
|---|---|
| Frustum culling | Ne pas dessiner ce qui est hors du champ de vision (automatique dans Godot) |
| Occlusion culling | Ne pas dessiner ce qui est caché derrière un mur (`OccluderInstance3D`, à poser en ville) |
| LOD | Modèles simplifiés au loin ; terrain en chunks de 3 niveaux de détail (`terrain_view.gd`) |
| Distances de visibilité | Herbe, cailloux et détails disparaissent au loin |
| Instances (`MultiMeshInstance3D`) | Végétation dessinée par milliers d'instances |
| Distances de visibilité (`visibility_range`) | Versions simplifiées ou masquées au loin, par nœud |
| Streaming par distance | Les chunks se chargent et se déchargent selon la **distance** (jamais selon la direction du regard, pour éviter les saccades) |

Côté serveur, la zone d'intérêt se base aussi sur la **distance**, pas sur le regard : ce qui est dans le dos du joueur
doit continuer d'exister (un loup qui approche par derrière).

**Un monde vivant :** chaque zone doit avoir des éléments d'ambiance en plus des ressources et des ennemis :
végétation animée par le vent, oiseaux, insectes, particules (pollen, lucioles, spores), sons d'ambiance, météo.

## Simulation partagée (`shared/sim`, T029)

`sim::step(état, input, terrain)` fait avancer un joueur d'un tick : marche, course (endurance), accroupi,
saut, gravité, marches de 25 cm, murs et pentes de plus de 45°. Le serveur l'applique pour faire autorité,
le client pour prédire (puis réconcilier) : **le résultat doit être identique au bit près** sur le serveur
(Linux, GCC) et le client (Windows, MSVC pour l'export Windows).

- **Que des entiers** : positions en 1/256 m (celles du réseau), vitesses en 1/256 m par tick, endurance
  de 0 à 1000. Pas de `float` : leurs résultats varient d'un compilateur à l'autre (contractions FMA,
  options d'optimisation). Sinus et cosinus viennent d'une table figée (`sim/FixedMath`), les racines d'un
  calcul entier.
- **Fonction pure** : aucun état caché, aucun hasard, aucune horloge. L'input est celui envoyé, déjà
  quantifié.
- **Terrain abstrait** (`sim::Terrain`) : le sol **sous une hauteur donnée** (`groundBelow` : sous le
  relief, on marche sur le sol du bunker ou de la grotte) et les volumes solides (`isSolid` : murs et
  plafonds). La vraie carte (`world::WorldTerrain`, T041) répond en entiers, identiquement des deux
  côtés : relief interpolé sur les triangles du relief, cases percées, volumes tournés (pavés et
  cylindres) élargis du rayon du joueur, rangés dans une grille de 16 m.
- Réglages provisoires dans `sim::MovementTuning` (vitesses de docs/GAMEPLAY.md), à ajuster en jouant.
- **Preuve du déterminisme (T030, `tests/test_determinism.cpp`)** : une partie scriptée de 2000 ticks
  (collines, falaises, course jusqu'à l'épuisement, sauts) produit une **empreinte de référence** figée.
  La CI la vérifie sous Linux (GCC, sanitizers) et sous Windows (MSVC, celui de l'export Windows) : si
  les deux passent, client et serveur calculent la même chose. Un changement voulu des règles ou des
  réglages change l'empreinte : la mettre à jour dans le même commit. D'autres tests vérifient que
  repartir d'un snapshot (`sim::restore`) puis rejouer retombe exactement sur l'état du serveur, et
  que le serveur (inputs en lots redondants) et la prédiction du client arrivent au même état.

### Dans Godot (T083 à T087)

L'extension C++ (`godot/extension/`) embarque `shared/` et expose quelques classes à GDScript :

- **`OdysseeWorld`** charge le même fichier monde que le serveur et fournit les maillages des chunks de
  terrain (avec leurs niveaux de détail), les blocs, les marqueurs et le sol sous un point.
- **`OdysseeMotion`** fait avancer le joueur avec `sim::step`, à 20 pas par seconde comme le serveur, et
  interpole l'affichage entre deux pas. Connecté, il **prédit** avec `client::Prediction` et se recale sur
  les snapshots.
- **`OdysseeConnection`** tient le `client::ServerLink` : poignée de main, empreinte de la carte, snapshots,
  autres joueurs interpolés, entités fixes (ressources, sacs, indices, postes).
- **`OdysseeSession`** traduit les messages fiables du serveur en signaux (inventaire, fabrication, mort,
  survivants, indices, carte explorée) et envoie les demandes du joueur.
- **`OdysseeCatalog`** lit `data/` (objets, recettes, survivants, histoire) avec le même code que le serveur.

**Repère** : la simulation compte en 1/256 m avec x est, y sud, z haut ; Godot a X est, Y haut, Z sud. La
conversion est dans `extension/src/Units.*`. Le solo lance `odyssee_server` en local (`local_server.gd`),
qui s'arrête quand le jeu se ferme (`--stop-on-stdin-close`).

## Modèle de threads (cible)

- **Serveur** : un thread de simulation (pas de verrous dans la logique de jeu), un thread réseau I/O,
  un thread de persistance alimenté par une file. La génération de chunks pourra passer sur un pool de workers.
- **Client** : thread principal de Godot (entrées + simulation locale), réseau dans la GDExtension.

## Conventions de code

- C++20, warnings stricts (`-Wall -Wextra -Wconversion…`), pas d'exceptions dans la boucle de simulation.
- Namespaces : `odyssee::net`, `odyssee::sim`, `odyssee::server`, `odyssee::client`…
- Membres privés préfixés `_`, types en `PascalCase`, fonctions en `camelCase`, constantes en `kPascalCase`.
- Formatage : `.clang-format` à la racine. Code et identifiants en anglais, documentation en français.
- Les décisions structurantes sont consignées en ADR dans [`docs/adr/`](adr/).

### Modularité

1. **Un fichier = une notion.** Une classe, ou un petit groupe de fonctions qui parlent de la même chose.
   Le nom du fichier dit ce qu'il contient.
2. **Une fonction = une action.** Nommée par un verbe (`createSocket`, `bindToPort`), elle tient sur un écran
   (~25 lignes). S'il faut écrire « et » pour la décrire, on la coupe en deux. Une fonction de haut niveau
   se lit comme une liste d'étapes qui appellent des fonctions plus petites.
3. **Le code propre à une plateforme** vit dans son propre dossier (`net/posix/`, `net/win32/`) ;
   le reste du code ne voit que l'interface commune.
4. **Code aéré** : une ligne vide entre chaque étape logique ; les commentaires expliquent le **pourquoi**.
5. **Les détails internes restent cachés** : `namespace` anonyme dans le `.cpp`, ou dossier `detail/`
   s'ils servent à plusieurs fichiers.
6. **Une branche = un sujet** : on ne mélange pas une fonctionnalité et une refactorisation dans la même PR.
7. **100 caractères maximum par ligne** (comptés en caractères : les accents ne comptent qu'une fois).
