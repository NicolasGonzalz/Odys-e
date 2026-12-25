# Planning

> Fichier généré par `scripts/planning.py render` depuis `planning/tasks.tsv` et `planning/milestones.tsv`.
> Pour modifier le planning : éditer les TSV, puis relancer le script.

- **Début :** lundi 16 nov. 2026 · **Fin prévue du MVP :** semaine 25 (9 mai 2027)
- **Équipe :** Nicolas, seul depuis décembre 2026 (code, art, carte) — voir [TEAM.md](TEAM.md)
- **Rythme :** ~12 h/semaine pour Nicolas (10–15 h), objectifs fixés semaine par semaine
- **Charge totale :** 626 h, 116 tâches
- **Suivi au quotidien :** GitHub Issues + Project (une issue par tâche)

## Règles du jeu

1. **Lundi** : on relit l'objectif de la semaine et on passe ses issues en « En cours ».
2. **Une tâche = une branche = une PR**, nommée d'après l'ID (`t021-paquet-header`).
3. **Dimanche** : bilan rapide. Ce qui n'est pas fini glisse à la semaine suivante, et on décale le planning plutôt que d'empiler.
4. **Fin de jalon** : démo + post d'avancement public.
5. Une tâche qui dépasse 2× son estimation est redécoupée.

## Jalons

| Jalon | Échéance | Objectif |
|---|---|---|
| **M0 — Conception & fondations** | 29 nov. 2026 | Documentation de conception complète (mystère, survivants, zones, style) et fondations techniques (logger, CI). |
| **M0.5 — Passage à Godot** | 24 janv. 2027 | ADR 0005 : client Godot 4 + GDExtension qui embarque shared, au niveau de l'ancien client Unreal, exporté pour Linux et Windows. |
| **M1 — Premier contact réseau** | 17 janv. 2027 | Couche UDP maison, handshake, plusieurs clients connectés au serveur du homelab. |
| **M2 — Mouvement fluide** | 7 févr. 2027 | Simulation partagée, prédiction, réconciliation, interpolation. |
| **M3 — Zone de départ** | 28 févr. 2027 | Zone de départ faite main, export de la carte, collisions et zone d'intérêt côté serveur. |
| **M4 — Récolter, fabriquer, enquêter** | 28 mars 2027 | ECS, ressources, inventaire, artisanat, premiers indices et journal. |
| **M5 — Survivre & persister (MVP)** | 25 avr. 2027 | Survie, mort avec sac au sol, persistance, menu solo/coop, codes d'invitation. |

## Avancement

| Jalon | Tâches faites | Heures faites | En cours |
|---|---|---|---|
| M0 — Conception & fondations | 9 / 11 | 24 / 31 h | — |
| M0.5 — Passage à Godot | 13 / 18 | 60 / 78 h | T090 |
| M1 — Premier contact réseau | 12 / 16 | 51 / 70 h | — |
| M2 — Mouvement fluide | 6 / 9 | 24 / 39 h | — |
| M3 — Zone de départ | 3 / 8 | 16 / 42 h | T039 |
| M4 — Récolter, fabriquer, enquêter | 15 / 17 | 86 / 98 h | — |
| M5 — Survivre & persister (MVP) | 34 / 37 | 246 / 268 h | T076 |

☑ fait · ◐ en cours · ☐ à faire. L'état vient de la colonne `etat` de `planning/tasks.tsv`.

## Semaine par semaine

### Semaine 1 — du 16 nov. 2026 · M0 · Nicolas 12 h · Coéquipier 9 h

| | ID | Qui | Tâche | h | Fini quand |
|---|---|---|---|---|---|
| ☑ | T001 | Les deux | Mystère : trame et chronologie de la catastrophe | 4 | docs/LORE.md décrit ce qui s'est passé, la chronologie et la vérité finale que le joueur reconstitue. |
| ☑ | T002 | Les deux | Fiches des survivants prédéfinis | 3 | 2 à 4 fiches (nom, passé, lien avec le mystère, traits visuels) dans docs/CHARACTERS.md ; décision sur « deux joueurs, même survivant ». |
| ☑ | T003 | Les deux | Règles de progression en coop | 2 | docs/VISION.md précise si artefacts, zones et journal sont partagés en coop. |
| ☑ | T004 | Nicolas | Logger commun | 2 | Module odyssee::log (niveaux, horodatage) utilisé par le serveur ; testé. |
| ☑ | T005 | Nicolas | Vérifier la CI et le badge | 1 | CI verte sur main, badge dans le README. |

### Semaine 2 — du 23 nov. 2026 · M0 · Nicolas 19 h · Coéquipier 10 h

| | ID | Qui | Tâche | h | Fini quand |
|---|---|---|---|---|---|
| ☐ | T006 | Nicolas | Plan des zones (Figma) | 4 | Carte macro des 5 zones (docs/ZONES.md) : départ, zones dangereuses, emplacements des boss et artefacts. |
| ☐ | T007 | Nicolas | Guide de style visuel (Figma) | 3 | Moodboard « retour à l'état sauvage », palette par zone, références de silhouettes low-poly. |
| ☑ | T008 | Nicolas | Construction, jour/nuit et météo | 2 | Choix documentés : type de construction, durée d'une journée, impact de la nuit. |
| ☑ | T009 | Les deux | Fiche détaillée de chaque zone | 3 | Pour chaque zone : ambiance, ressources, faune, ruines, indices, gardien, artefact. |
| ☑ | T067 | Les deux | Site de présentation (Vercel) | 4 | Site public sur odyssee-sage.vercel.app : accueil, univers et survivants, sans spoiler du mystère ; images reprises de art/. |
| ☑ | T069 | Les deux | Conception des systèmes de jeu | 3 | docs/GAMEPLAY.md : déplacement, artisanat (main, établi, forge), carte, GPS, menus, notifications, animations de combat. |

### Semaine 3 — du 30 nov. 2026 · M0.5 · Nicolas 10 h · Coéquipier 3 h

| | ID | Qui | Tâche | h | Fini quand |
|---|---|---|---|---|---|
| ☑ | T010 | Coéquipier | Projet Unreal, version figée et Git LFS | 3 | Projet dans UnrealEngine/Odysse/, version d'Unreal notée dans le README, Git LFS et verrouillage fonctionnels pour les deux. |
| ☑ | T011 | Nicolas | Plugin OdysseeNet embarquant odyssee_shared | 5 | Le plugin compile sous Windows ; un Blueprint appelle une fonction C++ qui utilise ByteWriter/ByteReader de shared. |
| ☑ | T012 | Nicolas | Pion 1re personne et terrain de test | 3 | Repris par T084 : joueur 1re personne sur le terrain du fichier monde, dans Godot. |
| ☐ | T013 | Nicolas | Blockout du premier survivant | 2 | Silhouette low-poly validée par rapport au concept Figma. |

### Semaine 4 — du 7 déc. 2026 · M0.5 · Nicolas 12 h · Coéquipier 0 h

| | ID | Qui | Tâche | h | Fini quand |
|---|---|---|---|---|---|
| ☐ | T014 | Nicolas | Modèle, rig et bras FPS du survivant 1 | 5 | Corps entier + bras FPS riggés, animations idle et marche. |
| ☐ | T015 | Nicolas | Import du survivant animé dans Godot | 3 | Le survivant Blender exporté en glTF s'affiche animé ; bras FPS visibles en vue subjective. |
| ☑ | T016 | Nicolas | Composant de mouvement maison | 4 | Le pion est déplacé par une fonction de mouvement de shared/ (et non par le CharacterMovementComponent). |

### Semaine 5 — du 14 déc. 2026 · M0.5, M1 · Nicolas 17 h · Coéquipier 0 h

| | ID | Qui | Tâche | h | Fini quand |
|---|---|---|---|---|---|
| ☐ | T017 | Nicolas | Bilan du passage à Godot | 2 | Critères de l'ADR 0005 vérifiés ; problèmes et ajustements notés. |
| ☑ | T018 | Nicolas | Abstraction socket UDP (POSIX) | 4 | Socket UDP non bloquante, envoi/réception, testée en local. |
| ☑ | T019 | Nicolas | Implémentation Winsock | 3 | Même API sous Windows ; compile dans la CI Windows. |
| ☑ | T020 | Nicolas | Job CI Windows | 3 | La CI compile shared + serveur + tests sous Windows. |
| ☐ | T058 | Nicolas | Animations de base du survivant 1 | 5 | Course, saut, frappe, récolte ; intégrées dans Unreal. |

### Semaine 6 — du 21 déc. 2026 · M0.5, M1 · Nicolas 19 h · Coéquipier 0 h

| | ID | Qui | Tâche | h | Fini quand |
|---|---|---|---|---|---|
| ☑ | T021 | Nicolas | En-tête de paquet, séquences et acks | 6 | Header (protocole, seq, ack, ack_bits) + comparaison modulaire, tests unitaires. |
| ☐ | T059 | Nicolas | Survivant 2 (Ilian) : modèle et rig | 5 | Corps + bras FPS riggés, animations de base réutilisées. |
| ☑ | T082 | Nicolas | Décision : client Godot en solo (ADR 0005) | 2 | ADR 0005 écrite ; docs et planning mis à jour pour le travail en solo sous Godot. |
| ☑ | T083 | Nicolas | Projet Godot et GDExtension | 6 | godot/ s'ouvre dans Godot 4 ; une GDExtension C++ compile shared/ sous Linux et Windows et répond depuis GDScript. |

### Semaine 7 — du 28 déc. 2026 · M0.5, M1 · Nicolas 24 h · Coéquipier 0 h

| | ID | Qui | Tâche | h | Fini quand |
|---|---|---|---|---|---|
| ☑ | T022 | Nicolas | Canal fiable et retransmission | 6 | Messages fiables livrés malgré 20 % de perte simulée en test. |
| ☐ | T060 | Nicolas | Prototype d'ambiance | 4 | Scène de test avec éclairage, brouillard, végétation au vent et cycle jour/nuit simple. |
| ☑ | T084 | Nicolas | Connexion, déplacement et prédiction | 8 | Le client Godot se connecte au serveur, construit le terrain du fichier monde et y déplace le joueur avec la prédiction de shared/. |
| ☑ | T085 | Nicolas | Monde synchronisé dans Godot | 6 | Autres joueurs interpolés ; ressources, sacs et indices affichés d'après les snapshots. |

### Semaine 8 — du 4 janv. 2027 · M0.5, M1 · Nicolas 31 h · Coéquipier 0 h

| | ID | Qui | Tâche | h | Fini quand |
|---|---|---|---|---|---|
| ☑ | T023 | Nicolas | Handshake avec challenge et timeouts | 6 | Connexion, refus de version, timeout 10 s, déconnexion explicite. |
| ☑ | T024 | Nicolas | Messages du protocole (inputs, état) | 4 | Types de messages sérialisés et testés. |
| ☑ | T025 | Nicolas | Simulateur de latence et de perte | 2 | Latence, gigue, perte et duplication configurables. |
| ☐ | T061 | Nicolas | Survivant 3 (Teo) : modèle et rig | 5 | Corps + bras FPS riggés. |
| ☑ | T086 | Nicolas | Interface Godot : HUD, sac, artisanat, bracelet | 8 | HUD des besoins et barre d'outils ; bracelet en écusson (maquette retenue) avec Sac et Fabrication branchés au serveur. |
| ☑ | T087 | Nicolas | Histoire, carte, survivant et menus dans Godot | 6 | Menu principal (solo, multijoueur, code), choix du survivant, intro, journal, carte partagée, menu pause. |

### Semaine 9 — du 11 janv. 2027 · M0.5, M1 · Nicolas 27 h · Coéquipier 5 h

| | ID | Qui | Tâche | h | Fini quand |
|---|---|---|---|---|---|
| ☑ | T026 | Nicolas | Sessions et diffusion de l'état | 5 | Le serveur gère jusqu'à 4 joueurs et diffuse leurs positions à chaque tick. |
| ☑ | T027 | Nicolas | Client Unreal connecté au serveur | 5 | Connexion via OdysseeNet, affichage des autres joueurs. |
| ☑ | T028 | Nicolas | Déploiement du serveur sur le homelab | 2 | Conteneur LXC, service systemd, odyssee.lan, Uptime Kuma. |
| ☑ | T062 | Coéquipier | HUD et menus dans Unreal | 5 | HUD, menu principal, menu pause et options faits directement dans Unreal (UMG/C++, sans Figma), branchés ensuite par T027 et T051. |
| ☑ | T088 | Nicolas | Exports Linux et Windows en CI | 4 | GitHub Actions produit le client Godot pour Linux et Windows (GDExtension compilée pour les deux), téléchargeable. |
| ☑ | T089 | Nicolas | Retrait du client Unreal | 2 | UnrealEngine/ et ses outils retirés une fois que Godot fait tout ce qu'il faisait ; docs nettoyées. |
| ◐ | T090 | Nicolas | Décor low-poly du client Godot | 6 | Arbres, herbes, rochers, maisons et immeubles affichés sur toute la carte (modèles Blender par milliers d'instances), sol à facettes. |
| ☑ | T091 | Nicolas | HUD à icônes (vie, faim, soif, endurance) | 3 | Jauges avec les icônes de art/ui (cœur, viande, goutte, éclair), barre en segments, valeur, alerte sous 25 % ; style holo à coins coupés partout. |

### Semaine 10 — du 18 janv. 2027 · M2 · Nicolas 17 h · Coéquipier 0 h

| | ID | Qui | Tâche | h | Fini quand |
|---|---|---|---|---|---|
| ☑ | T029 | Nicolas | Simulation de mouvement partagée | 5 | shared/sim : marche, course (endurance), saut + collisions de base, utilisé par client et serveur. |
| ☑ | T030 | Nicolas | Tests de déterminisme | 3 | Même suite d'inputs = même état, client et serveur. |
| ☑ | T031 | Nicolas | Prédiction côté client | 4 | Le joueur local bouge sans attendre le serveur. |
| ☐ | T063 | Nicolas | Survivant 4 (Nadia) : modèle et rig | 5 | Corps + bras FPS riggés. |

### Semaine 11 — du 25 janv. 2027 · M2 · Nicolas 18 h · Coéquipier 0 h

| | ID | Qui | Tâche | h | Fini quand |
|---|---|---|---|---|---|
| ☑ | T032 | Nicolas | Réconciliation | 5 | Correction + rejeu des inputs, lissage des petites erreurs. |
| ☑ | T033 | Nicolas | Interpolation des entités distantes | 5 | Les autres joueurs bougent sans saccades à 150 ms + 5 % de perte. |
| ☑ | T034 | Nicolas | HUD de debug réseau | 2 | RTT, perte, ko/s, corrections affichés à l'écran. |
| ☐ | T064 | Nicolas | Kit de végétation low-poly | 6 | Arbres, buissons, herbe, lierre, mousse ; herbe animée par le vent dans Unreal. |

### Semaine 12 — du 1 févr. 2027 · M2 · Nicolas 4 h · Coéquipier 0 h

| | ID | Qui | Tâche | h | Fini quand |
|---|---|---|---|---|---|
| ☐ | T035 | Nicolas | Semaine tampon + post d'avancement | 4 | Retard rattrapé, post public M1/M2 publié. |

### Semaine 13 — du 8 févr. 2027 · M3 · Nicolas 6 h · Coéquipier 6 h

| | ID | Qui | Tâche | h | Fini quand |
|---|---|---|---|---|---|
| ☑ | T036 | Coéquipier | Terrain de la zone de départ | 6 | Relief, chemins et lieux de l'Abri (docs/ZONES.md) dans Unreal. |
| ☐ | T037 | Nicolas | Kit de ruines modulaires | 6 | Murs, sols, débris, véhicules, végétation de ruines exportés vers Unreal. |

### Semaine 14 — du 15 févr. 2027 · M3 · Nicolas 12 h · Coéquipier 0 h

| | ID | Qui | Tâche | h | Fini quand |
|---|---|---|---|---|---|
| ☐ | T038 | Nicolas | Marqueurs de gameplay | 4 | Points ResourceSpawn, ClueSpot, BossArena, ZoneGate posés dans le plan de tools/worldgen et placés dans la zone de départ. |
| ◐ | T039 | Nicolas | Outil d'export de la carte | 6 | tools/worldgen produit le fichier monde (relief, collisions, marqueurs) lu par le serveur et par Godot. |
| ☑ | T040 | Nicolas | Format du fichier monde | 2 | Format documenté et versionné. |

### Semaine 15 — du 22 févr. 2027 · M3, M4 · Nicolas 18 h · Coéquipier 6 h

| | ID | Qui | Tâche | h | Fini quand |
|---|---|---|---|---|---|
| ☑ | T041 | Nicolas | Chargement de la carte et collisions serveur | 8 | Le serveur charge la carte par chunks et applique les collisions du terrain. |
| ☐ | T042 | Nicolas | Zone d'intérêt (AOI) | 4 | Chaque joueur ne reçoit que les entités proches. |
| ☐ | T065 | Nicolas | Habillage de la zone de départ | 6 | Centre de stase, village, ferme, pont effondré, premier cocon habillés dans Godot ; visibilité optimisée. |
| ☑ | T071 | Coéquipier | Postes d'artisanat (Blender) | 6 | Établi, forge et table de cartographie : modèles posables, .fbx et icônes. |

### Semaine 16 — du 1 mars 2027 · M4 · Nicolas 26 h · Coéquipier 11 h

| | ID | Qui | Tâche | h | Fini quand |
|---|---|---|---|---|---|
| ☑ | T043 | Nicolas | ECS serveur | 6 | Entités et composants, système de mise à jour par tick. |
| ☑ | T044 | Nicolas | Ressources récoltables avec repousse | 6 | Arbres et rochers récoltables, repousse côté serveur. |
| ☑ | T066 | Coéquipier | Objets, outils et ressources | 5 | Hache, pioche, ressources au sol, icônes d'inventaire. |
| ☑ | T068 | Les deux | Matériaux transformés et munitions | 4 | Planches, bâton, lingot de métal, munitions de pistolet et de fusil : .blend, .fbx et icônes d'inventaire, dans le style des outils. |
| ☑ | T070 | Coéquipier | Objet carte (Blender) | 2 | Carte vierge (seule la zone de départ dessinée) : .blend, .fbx et icône d'inventaire. |
| ☑ | T094 | Nicolas | Bunkers à code | 10 | Cinq refuges fermés par une porte à code ; chaque code est écrit dans un indice en ville, on le tape sur le pavé, la porte s'ouvre pour tout le groupe et le reste ; testé à pied sur la vraie carte et vu en jeu. |

### Semaine 17 — du 8 mars 2027 · M4 · Nicolas 20 h · Coéquipier 0 h

| | ID | Qui | Tâche | h | Fini quand |
|---|---|---|---|---|---|
| ☑ | T045 | Nicolas | Inventaire synchronisé | 6 | Inventaire serveur, mis à jour via le canal fiable. |
| ☑ | T046 | Nicolas | Objets et recettes data-driven | 6 | Objets et recettes décrits dans des fichiers de données. |
| ☐ | T072 | Nicolas | Animations de combat | 8 | Animations de docs/GAMEPLAY.md § 7 (bras FPS + corps entier), intégrées dans Unreal. |

### Semaine 18 — du 15 mars 2027 · M4 · Nicolas 10 h · Coéquipier 8 h

| | ID | Qui | Tâche | h | Fini quand |
|---|---|---|---|---|---|
| ☑ | T047 | Nicolas | Artisanat | 4 | Fabriquer à la main, à l'établi ou à la forge (postes posés dans le monde) consomme les ressources, validé par le serveur. |
| ☑ | T048 | Coéquipier | UI d'inventaire et d'artisanat | 8 | Maquettes Figma intégrées en UMG, glisser-déposer, branchées sur l'état fourni par OdysseeNet. |
| ☑ | T074 | Nicolas | Exploration et carte commune (serveur) | 6 | Chunks vus par joueur, report à une table de cartographie, carte commune sauvegardée avec le monde. |

### Semaine 19 — du 22 mars 2027 · M4 · Nicolas 12 h · Coéquipier 8 h

| | ID | Qui | Tâche | h | Fini quand |
|---|---|---|---|---|---|
| ☑ | T049 | Les deux | Indices lisibles et journal du joueur | 8 | Lire un journal ou une inscription l'ajoute au journal (commun + personnel). |
| ☐ | T050 | Nicolas | Tampon + post d'avancement M3/M4 | 4 | Retard rattrapé, post publié. |

### Semaine 20 — du 29 mars 2027 · M5 · Nicolas 16 h · Coéquipier 6 h

| | ID | Qui | Tâche | h | Fini quand |
|---|---|---|---|---|---|
| ☑ | T051 | Les deux | Santé, faim, soif, endurance | 6 | Stats simulées par le serveur (Nicolas), HUD côté client (coéquipier). |
| ☑ | T052 | Nicolas | Mort, sac au sol et réapparition | 6 | Inventaire laissé sur place, récupérable ; réapparition au point de repos. |
| ◐ | T076 | Nicolas | Boussole du bracelet (ancien GPS) | 4 | Flèche vers le prochain point d'intérêt et détecteur de cocons, dans l'onglet Carte du bracelet ; recharge solaire (BRACELET.md). |

### Semaine 21 — du 5 avr. 2027 · M4, M5 · Nicolas 31 h · Coéquipier 0 h

| | ID | Qui | Tâche | h | Fini quand |
|---|---|---|---|---|---|
| ☑ | T053 | Nicolas | Persistance SQLite | 10 | Joueurs, inventaires et modifications du monde sauvegardés et rechargés. |
| ☑ | T054 | Nicolas | Test de redémarrage du serveur | 2 | Arrêt/redémarrage sans perte, automatisé. |
| ☑ | T073 | Nicolas | Notifications du HUD | 3 | Messages courts de docs/GAMEPLAY.md § 6 : 3 au maximum, regroupés, sans interrompre le jeu. |
| ☑ | T075 | Nicolas | Grande carte plein écran | 6 | Touche M : biomes dévoilés, chemins, points d'intérêt, position des joueurs ; pas de mini-carte. |
| ☑ | T078 | Nicolas | Carnet de survie | 4 | Premières fois de chaque joueur (récolte, fabrication, repas) retenues, envoyées et sauvegardées ; onglet Survie du bracelet (BRACELET.md § 5). |
| ☐ | T079 | Nicolas | Bracelet de stase : modèle et geste | 6 | Modèle du bracelet, animation « lever le poignet » en vue 1re personne, écran ou hologramme choisi. |

### Semaine 22 — du 12 avr. 2027 · M5 · Nicolas 82 h · Coéquipier 0 h

| | ID | Qui | Tâche | h | Fini quand |
|---|---|---|---|---|---|
| ☑ | T055 | Nicolas | Menu principal et serveur local intégré | 8 | Solo (serveur en arrière-plan), Rejoindre, Favoris, Héberger ; choix du survivant. |
| ☑ | T056 | Nicolas | Codes d'invitation V1 | 4 | Connexion refusée sans le bon code. |
| ☑ | T077 | Nicolas | Menu pause, touches et sauvegardes | 6 | Pause réelle en solo, touches modifiables, sauvegarder, charger, nouvelle partie ; sauvegarde automatique. |
| ☑ | T080 | Nicolas | Bracelet de stase : les cinq onglets | 10 | Sac, Fabrication, Survie, Histoire (frise chronologique à trous), Carte, sur le bracelet ; le temps continue ; raccourcis décidés. |
| ☑ | T081 | Nicolas | Dégâts des armes et vie des survivants | 3 | Chaque arme et outil a ses dégâts, son type (contondant, tranchant, perçant, balle), sa portée et sa cadence dans data/items.txt ; un survivant a 100 PV (docs/COMBAT.md). |
| ☑ | T095 | Nicolas | La Sentinelle des Portes : combat | 12 | Modèle animé et sonorisé ; le serveur la fait vivre (réveil, déplacements, quatre attaques, surchauffe, mort) ; coups des joueurs avec leurs armes, barre de vie, coups reçus visibles (docs/BOSS.md). |
| ☑ | T096 | Nicolas | Postes posés dans le monde | 8 | Établi, forge, feu, coffres et sac de couchage se posent avec un aperçu, se reprennent, servent à tous et sont sauvegardés ; les recettes d'établi et de forge marchent ; coffres ouverts à côté du sac. |
| ☑ | T097 | Nicolas | Équilibrage de la récolte et du butin | 3 | Quantités et durées par outil (main, pierre, métal), armes rares dans les rayons et armoires de la ville, tirées au sort par le serveur (docs/GAMEPLAY.md). |
| ☑ | T098 | Nicolas | Animations de fabrication | 4 | Mains qui nouent ou martèlent selon le poste, ingrédients qui arrivent, objet qui prend forme, barre de progression ; geste visible par les autres joueurs ; nuage de poussière en posant un poste. |
| ☑ | T099 | Nicolas | Boire et cuire | 4 | La gourde se remplit à la rivière (eau sale), le feu de camp purifie l'eau et cuit la viande ; cru ou sale rend malade ; ce qui ne tient pas dans le sac tombe au sol au lieu d'être perdu. |
| ☑ | T100 | Nicolas | Prise en main des objets | 3 | Chaque objet est tenu comme il faut à la 1re personne : manche au poing, arme par la crosse et le fût, petit objet dans la paume ouverte, gros objet à deux mains ; les mains touchent ce qu'elles fabriquent. |
| ☑ | T101 | Nicolas | Rechargement des armes | 4 | Chargeurs côté serveur (pistolet 6, fusil 5, arc et arbalète 1), touche R, compteur dans la barre d'outils ; gestes à la 1re personne avec pièces mobiles (barillet, pompe, corde, flèche), vus par les autres joueurs. |
| ☑ | T102 | Nicolas | Animations des animaux | 5 | Dix espèces animées sans retoucher les modèles : repos, alerte, broute, trois allures sans pieds qui glissent, menace, attaque, touché, mort ; vol complet des oiseaux ; répétition en jeu avec `--faune`. |
| ☑ | T103 | Nicolas | Animaux vivants | 8 | Douze animaux dans data/creatures.txt, chacun dans sa zone (lapin et loup blancs en montagne) ; ils fuient, menacent, chassent en meute ou s'envolent ; on les approche accroupi, on les tue, on les dépèce ; sons compris. |

### Semaine 23 — du 19 avr. 2027 · M5 · Nicolas 34 h · Coéquipier 0 h

| | ID | Qui | Tâche | h | Fini quand |
|---|---|---|---|---|---|
| ☐ | T057 | Nicolas | Playtest, corrections et sortie du MVP | 12 | Session de jeu avec des amis sur le homelab, bugs bloquants corrigés, post MVP. |
| ☑ | T104 | Nicolas | Ville d'après l'image de référence | 8 | Rues inondées à reflets, platanes géants, lierre dense, brume et rayons par zone, HUD refait (nom de la zone, but, signes vitaux, viseur), mains nues, pied de biche ; comparé à zone-2-ville-engloutie.jpg. |
| ☑ | T105 | Nicolas | Terres noyées : décor et ambiance | 8 | Cinq grandes serres, village sur pilotis, marais et nénuphars, flore lumineuse, brume violette, nuages chimiques et spores (affichage) ; collisions exportées. |
| ☑ | T106 | Nicolas | Boss des zones 2 et 3 à leur place | 6 | Mère des marais, Décontamineur et fourgon exportés en couleurs simples, posés par le serveur et visibles en jeu ; pas encore de combat. |

### Semaine 24 — du 26 avr. 2027 · M5 · Nicolas 40 h · Coéquipier 0 h

| | ID | Qui | Tâche | h | Fini quand |
|---|---|---|---|---|---|
| ☑ | T107 | Nicolas | Arènes des boss et accès à la neige | 10 | Cinq arènes en place avec leur boss (racines, place, cave, mine de glace, Grande Porte), neige et blizzard en zone 4 ; un joueur simulé atteint chaque arène et entre dans chaque grotte ; on ne tombe plus à travers les pentes. |
| ☑ | T108 | Nicolas | Fermeture des arènes | 10 | Chaque arène se ferme quand le combat commence, avec son animation et ses sons (ronces, éboulement, barrières, blizzard) ; elle se rouvre à la victoire ou si tous meurent. |
| ☑ | T109 | Nicolas | Ville fluide et rues finies | 8 | Grands modèles remplacés au loin par des images plates (photographiées au chargement), soleil moins éblouissant, mares et flaques au lieu d’une nappe partout, bitume fissuré, bus, feux tricolores et caisses dans les rues. |
| ☑ | T110 | Nicolas | Décor du Site des Portes | 8 | Avant-poste, hangars à fouiller, pylônes, camions et épaves enneigés posés d’après la planche ; la glace du lac porte les joueurs et se fissure ; un joueur simulé atteint l’avant-poste et les hangars. |
| ☑ | T111 | Nicolas | Modèles sans pièce en l’air ni face qui clignote | 4 | check_loose.py cherche les morceaux qui ne touchent rien, check_overlap.py les faces superposées ; une vingtaine de décors réparés, faces écartées à l’export, peau de la Mère fondue, camion refait, plus d’immeuble ni d’épave en l’air sur une pente. |

### Semaine 25 — du 3 mai 2027 · M5 · Nicolas 74 h · Coéquipier 0 h

| | ID | Qui | Tâche | h | Fini quand |
|---|---|---|---|---|---|
| ☑ | T112 | Nicolas | Grand bunker de la montagne | 14 | Grande Porte ouverte par la clé refondue des trois morceaux, quai, wagon, hall, trois ailes à rallumer, salle de contrôle, levier et tunnel ; objectif du moment à l'écran. Indices et lore du bunker ensuite. |
| ☑ | T113 | Nicolas | Muraille de la zone 5 | 10 | Muraille de racines infranchissable, montagne comprise ; elle rentre sous terre quand le levier est abaissé, pour tous et pour de bon ; les loups de Gaïa apparaissent alors dans les quatre autres zones. |
| ☑ | T114 | Nicolas | Décor des Terres noyées | 8 | Barrage fissuré et station de dispersion où l’on monte et entre, voitures noyées, racines géantes à lianes, parabole, pneus, lames rouges, nuages de spores jaune-vert, plus de bitume fissuré hors des rues ; un joueur simulé atteint la crête et les deux postes. |
| ☑ | T115 | Nicolas | Ciel et air : jour, nuit, météo, froid, gaz | 10 | Journée de 40 min, cinq météos, sommeil à plusieurs, température ressentie, manteau, toxine, masque et cartouches ; sauvegardés, testés (docs/GAMEPLAY.md § 8). |
| ☑ | T116 | Nicolas | Ciel et air à l’écran | 10 | Soleil, lune et étoiles, pluie arrêtée par les toits, orage, blizzard ; givre, voile de gaz et masque sur la vue ; jauges, conseils et sons ; masque visible sur les autres ; torche et lampe éclairent. |
| ☑ | T117 | Nicolas | Combat des quatre autres boss | 16 | Mère des marais, Décontamineur, fourgon et Foreur se battent : attaques, point faible, animations, effets et sons ; corps allongé, contournement des obstacles, vue et tirs sous terre ; dix minutes simulées dans chaque arène sans se coincer. |
| ☑ | T118 | Nicolas | Indices à leur place | 6 | Chaque indice est posé près d'un marqueur de la carte (magasin, serre, hangar…) ; huit indices écrits pour la zone 4 ; un test vérifie qu'on va à pied jusqu'aux quarante. |
