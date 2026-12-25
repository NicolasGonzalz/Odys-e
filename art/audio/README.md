# Sons du jeu

Les sons sont **fabriqués par script** à partir de deux matières : des enregistrements libres (`sources/`) et
des sons de synthèse (`atelier/synth.py`). Rien n'est retouché à la main, donc tout peut être refait.

```sh
python3 art/audio/build.py [nom…]                        # recettes -> art/exports/audio (quelques secondes)
scripts/godot_assets.py                                  # -> godot/assets
godot --headless --path godot --import
```

- `recettes/` : un fichier par famille (pas, récolte, interface, ambiances, robot, survie, armes, animaux, ciel, monstres, arènes, trame). Chaque ligne de `SOUNDS` donne le
  nom, la recette, le nombre de variantes et le niveau (dB).
- `atelier/` : découper, filtrer, mélanger, mettre en boucle, synthétiser.
- Un nom avec plusieurs variantes est tiré au hasard en jeu, sans répéter la dernière (`SoundBank`).

Vérifier ce que le jeu fait entendre, sans haut-parleurs :
`godot --headless --path godot -- --offline --walk --wait 10 --record son.wav`.

## Origine des enregistrements

Tous sont sous licence **CC0** (domaine public) et viennent d'[OpenGameArt](https://opengameart.org). La licence
n'oblige pas à citer les auteurs ; on le fait quand même. Ne rien ajouter ici qui ne soit pas CC0.

| Dossier | Page OpenGameArt |
|---|---|
| `pas/` | `fantozzis-footsteps-grasssand-stone` |
| `neige/` | `42-snow-and-gravel-footsteps` (Corsica_S, Iwan Gabovitch) |
| `feuilles/` | `20-rustles-dry-leaves` |
| `bois/`, `metal/` | `100-cc0-metal-and-wood-sfx` |
| `pierre/`, `objets/item_*`, `objets/book_*` | `80-cc0-rpg-sfx` |
| `objets/hit_*`, `metal/explosion`, `metal/gong_*`, `metal/metal_0*`, `metal/metal_12`, `metal/slam_*` | `100-cc0-sfx` |
| `eau/` | `40-cc0-water-splash-slime-sfx` |
| `interface/` | `interface-sounds` (Kenney) |
| `nature/birds-isaiah658` | `ambient-bird-sounds` (isaiah658) |
| `nature/Forest_Ambience` | `forest-ambience` |
| `nature/crickets-oneloop` | `crickets-ambient-noise-loopable` |
| `nature/atmo` | `dripping-water-loop` |
| `nature/VistulaShort` | `sea-and-river-wave-sounds` (40 premières secondes) |
