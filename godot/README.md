# Client Godot

Le client du jeu (ADR 0005) : un projet Godot 4.8 et une extension C++ (GDExtension) qui embarque
`shared/` (réseau, prédiction, carte, catalogue). La présentation est en GDScript (`scripts/`).

## Compiler l'extension

```sh
cmake -S . -B build-godot -DODYSSEE_BUILD_GODOT=ON -DODYSSEE_BUILD_CLIENT=OFF \
      -DODYSSEE_BUILD_SERVER=OFF -DODYSSEE_BUILD_TESTS=OFF
cmake --build build-godot -j8
```

La bibliothèque arrive dans `godot/bin/` (non versionné), là où `odyssee.gdextension` la cherche.
La première compilation de godot-cpp prend quelques minutes ; les suivantes, quelques secondes.

## Modèles et icônes

Godot ne lit que les fichiers de son projet : `scripts/godot_assets.py` recopie `art/exports`
(modèles, palettes, icônes, sons) dans `godot/assets/`, non versionné. À relancer après une
reconstruction dans Blender.

## Lancer

```sh
godot --path godot                                         # menu principal
godot --path godot -- --solo                               # partie seule (serveur local lancé par le jeu)
godot --path godot -- --offline                            # seul sur la carte, sans serveur
godot --path godot -- --spawn ferme                        # idem, au marqueur « ferme » de la carte
godot --path godot -- --connect 127.0.0.1:27015 --name Nico [--invite CODE]
godot --path godot --editor                                # l'éditeur
```

Essais automatiques : `--walk` (avance tout droit), `--screenshot fichier.png` (capture après
`--wait` secondes, 4 par défaut, puis quitte), `--bracelet N` (ouvre l'onglet N du bracelet),
`--survivor N` (incarne le survivant N sans passer par l'écran du choix), `--boss [mouvement ou boss[:mouvement]]` (répétition d'un boss, voir `docs/BOSS.md`), `--faune [espèce[:mouvement]]` (répétition des animaux, voir `docs/FAUNE.md`), `--solo --trial x,y` (partie d'essai : apparition là, armé, sans sauvegarde ; `x,y,22` : à 22 h ; `x,y;étape,étape` : ces étapes de la trame déjà franchies), `--hour H` et `--weather clear|cloudy|rain|storm|fog` (heure et météo fixées), `--air frost|poison|mask` (ce que l'air fait à la vue), `--slot N` (case tenue), `--strike` (frappe sans arrêt), `--aim` (vise le boss), `--camp [poste]` (pose établi, forge, feu et coffre, ou un seul), `--hold objet` (le tient en main), `--open poste` (s'en sert), `--craft recette` (la fabrique), `--use N` (presse E N fois sur l'objet tenu ou l'eau), `--record fichier.wav`
(enregistre tout ce qu'on entend ; avec `godot --headless`, se ferme après `--wait` secondes).

Touches : ZQSD (touches physiques : WASD en QWERTY), espace, Maj (courir), Ctrl
(s'accroupir), E (utiliser), R (recharger), G (masque à gaz), clic gauche, 1 à 5 et molette (barre d'outils), Tab (bracelet ;
I sac, C fabrication, J histoire, M carte), Échap (menu pause, ou ferme le bracelet). Toutes se changent dans Options.

## Organisation

- `extension/src/` : classes C++ exposées à GDScript (préfixe `Odyssee`), une notion par fichier.
- `scripts/` : comportement des scènes, en GDScript.
- `scripts/audio/` : sons (voir `art/audio/README.md`) : ambiance du lieu, pas selon le sol, récolte, corps,
  événements ; volumes dans Options.
- `scripts/mood/` : lumière et brume des zones, heure du jour, pluie, neige, gaz du marais.
- `scenes/` : scènes Godot (texte, versionnées sans verrou LFS).

## Exporter le jeu (Linux, Windows)

```sh
scripts/godot_templates.py   # une fois : modèles d'export Linux et Windows (~170 Mo)
cmake -S . -B build-godot-release -DCMAKE_BUILD_TYPE=Release -DODYSSEE_BUILD_GODOT=ON \
      -DGODOTCPP_TARGET=template_release -DODYSSEE_BUILD_CLIENT=OFF -DODYSSEE_BUILD_TESTS=OFF \
      -DODYSSEE_STATIC_SERVER=ON
cmake --build build-godot-release -j8
scripts/package_client.py linux --server build-godot-release/server/odyssee_server
```

Le jeu assemblé (`build-export/linux/`) contient l'export Godot, le serveur du solo, `data/` et
`world/`. Pour Windows, l'extension (DLL) et le serveur se compilent avec MSVC : la CI s'en charge
(workflow « Paquets », artefacts `odyssee-linux` et `odyssee-windows`).
