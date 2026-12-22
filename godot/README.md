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

## Lancer

```sh
godot --path godot            # le jeu
godot --path godot --editor   # l'éditeur
```

## Organisation

- `extension/src/` : classes C++ exposées à GDScript (préfixe `Odyssee`), une notion par fichier.
- `scripts/` : comportement des scènes, en GDScript.
- `scenes/` : scènes Godot (texte, versionnées sans verrou LFS).
