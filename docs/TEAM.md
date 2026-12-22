# Équipe & façon de travailler

## Rôles

Depuis le 2026-12-22, **Nicolas fait le projet seul** (ADR 0005) : serveur, `shared/`, client Godot, Blender,
cartes, infrastructure, lore. Le « qui » du [planning](PLANNING.md) vaut donc `nicolas` pour toutes les tâches à venir ;
les tâches déjà faites gardent leur responsable d'origine.

## Poste de travail

- **Linux** pour tout : serveur, `shared/`, client Godot, Blender, outils de génération.
- **Windows** (dual-boot) seulement pour tester l'export Windows du client Godot et la compilation MSVC.
- Le client de debug raylib reste utile pour tester le serveur et le réseau sans lancer Godot.

## Git

- **Une tâche = une branche = une Pull Request**, nommée d'après l'ID (`t021-paquet-header`), avec `Closes #N`.
- **Git LFS** pour les fichiers binaires (art, audio, voir `.gitattributes`). Les scènes et scripts Godot sont du texte :
  pas besoin de verrou LFS.
- On ne fusionne jamais sur `main` avec une CI rouge.

## Rituels

- **Lundi** : objectifs de la semaine, issues déplacées en « En cours ».
- **Dimanche** : bilan rapide (fait, bloqué, à décaler).
- **Fin de jalon** : démo jouée (avec des amis testeurs si possible), post d'avancement.
