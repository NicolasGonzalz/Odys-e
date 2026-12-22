# ADR 0005 — Retour à Godot 4 : le projet se fait seul

- **Statut :** **accepté** (2026-12-22)
- **Remplace :** [ADR 0003](0003-client-unreal.md) (client Unreal Engine 5)
- **Reprend :** [ADR 0002](0002-client-godot.md) (client Godot), dont l'architecture et les critères restent valables

## Contexte

L'ADR 0003 avait choisi Unreal pour **une seule raison** : le coéquipier, à l'aise sous Unreal, devait passer le plus
de temps dans le moteur (cartes, intégration). Le travail en duo s'arrête : **Nicolas continue seul**.

Seul, ce qui comptait le moins devient décisif :

- **Développer sous Linux**, là où se trouvent déjà le serveur, `shared/`, les outils et le homelab. L'éditeur Unreal
  impose Windows (dual-boot) pour tester le client.
- **Des fichiers que l'assistant de code peut lire, modifier et vérifier.** Les scènes Godot (`.tscn`) et les
  ressources (`.tres`) sont du texte ; Godot se lance sans fenêtre (`--headless`) pour importer, tester et exporter.
  Sous Unreal, les cartes et Blueprints sont binaires, et le C++ du client ne peut pas être compilé hors de l'éditeur
  Windows (ex. : le bracelet en écusson, écrit sans jamais être compilé).
- **Plus de Git LFS ni de verrous** pour les scènes : elles se fusionnent comme du code.
- **Le style low-poly** n'utilise ni Lumen ni Nanite : le rendu de Godot suffit.
- **La carte** : faire le terrain dans l'éditeur Unreal bloquait. Le relief et le fichier monde du serveur viennent
  déjà de `tools/worldgen/` ; Godot peut construire le terrain **à partir du même fichier monde** que le serveur.

## Décision

- **Client : Godot 4** (dernière version stable au lancement de la migration, puis **figée** et notée dans le README),
  dans `godot/`. Exports **Linux et Windows** dès le MVP.
- **Pont : une GDExtension C++** (godot-cpp) qui compile les sources de `shared/`, comme le faisait le plugin
  `OdysseeNet` : réseau UDP maison, simulation partagée (prédiction identique au serveur), catalogues de données,
  chargement du fichier monde. Le multijoueur intégré de Godot n'est **jamais** utilisé.
- **Présentation en GDScript** (scènes, UI, effets) ; tout ce qui touche à la simulation ou au réseau reste en C++.
- **Assets** : Blender → **glTF (.glb)** → Godot (les `.fbx` d'Unreal sont remplacés au fur et à mesure).
- **Serveur, protocole, données et homelab : inchangés.** Le serveur ne sait pas quel client lui parle.
- **Migration pas à pas** (une tâche = une branche = une PR), le client Unreal restant dans le dépôt jusqu'à ce que
  Godot fasse tout ce qu'il faisait :
  1. T082 — cette décision ;
  2. T083 — projet Godot et GDExtension qui compile `shared/` (Linux, puis Windows) ;
  3. T084 — connexion au serveur, déplacement et prédiction sur le terrain du fichier monde ;
  4. T085 — monde synchronisé : autres joueurs, ressources, sacs, indices ;
  5. T086 — interface : HUD, sac, artisanat, bracelet de stase ;
  6. T087 — histoire, carte, choix du survivant, menus ;
  7. T088 — exports Linux et Windows par la CI (GitHub Actions) ;
  8. T089 — retrait de `UnrealEngine/`.

## Conséquences

**Positives**
- Tout le développement se fait sous Linux ; Windows ne sert plus qu'à tester l'export.
- Le client se vérifie comme le reste : compilation de la GDExtension en CI, scènes lisibles, captures d'écran.
- Projet léger (éditeur ~150 Mo), dépôt allégé une fois Unreal retiré.

**Négatives / à gérer**
- **Réécriture du client** (~7 000 lignes de C++ Unreal : pont réseau, contrôleur, interface). La logique de jeu
  n'est pas concernée : elle est dans `shared/` et `server/`.
- Les cartes Unreal (`MainMap`, `Lvl_Relief`) sont abandonnées ; le terrain vient du fichier monde.
- Le bracelet en écusson (branche `t080-ecusson`) est refait en Godot à partir de la même maquette ; ses icônes et
  modèles sont gardés.
- `shared/` doit toujours compiler sous **GCC, Clang et MSVC** (export Windows), sans exceptions ni RTTI.
