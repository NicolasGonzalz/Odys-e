# Zones, bestiaire et fil des révélations

> **Statut : brouillon (T009).** Tous les noms (zones, lieux, créatures) sont **provisoires**.
> Voir [LORE.md](LORE.md) pour la trame et [CHARACTERS.md](CHARACTERS.md) pour les survivants.

## Vue d'ensemble

![Carte du monde](../art/concepts/monde/carte-du-monde-plan.png)

*Carte de référence : 4 × 3 km. Version illustrée : [carte-du-monde-illustree.jpeg](../art/concepts/monde/carte-du-monde-illustree.jpeg).
Les coordonnées exactes sont dans [`tools/worldgen/world_layout.json`](../tools/worldgen/world_layout.json).*

![Fiche des biomes](../art/concepts/monde/fiche-des-biomes.png)


```
                 ┌──────────────────────┐
                 │  5. LE CŒUR          │  forêt primordiale
                 └──────────▲───────────┘
                            │ par le grand bunker (la muraille tombe)
┌──────────────────┐   ┌────┴──────────────────┐
│ 3. TERRES NOYÉES │   │ 4. SITE DES PORTES    │  plateau, montagne
│ marais, serres   │   │ complexe d'Odyssée    │
└───────▲──────────┘   └──────────▲────────────┘
        │ souche (spores)          │ clé d'accès (sites blindés)
        └──────────┐     ┌─────────┘
              ┌────┴─────┴──────┐
              │ 2. VILLE        │  ville moyenne engloutie
              │    ENGLOUTIE    │
              └───────▲─────────┘
                      │ pont réparé
              ┌───────┴─────────┐
              │ 1. L'ABRI       │  campagne, centre de stase
              └─────────────────┘
```

| # | Zone | Danger | Boss | Artefact → ce qu'il débloque | Dans le MVP ? |
|---|---|---|---|---|---|
| 1 | L'Abri | ★☆☆☆☆ | — (épreuve : rétablir le courant) | — | Oui |
| 2 | La Ville engloutie | ★★☆☆☆ | Le Gardien du recrutement | **Clé d'accès** → sites blindés d'Odyssée (Site des Portes) | Oui |
| 3 | Les Terres noyées | ★★★☆☆ | La Mère des marais (Cœur de Gaïa) | **Souche** → résister aux spores | Oui |
| 4 | Le Site des Portes | ★★★★☆ | La Sentinelle des Portes | **Morceau du plateau** (voir « La Grande Clé ») | v1 |
| 5 | Le Cœur | ★★★★★ | Le Cœur originel (combat ou apaisement) | — Choix final | v2 |

Les zones 1 à 4 sont accessibles dans l'ordre qu'on veut ; seule la zone 5 est fermée, par la muraille. Le verrou de la trame est
la **Grande Porte**.

### La Grande Clé

Décidé par Nicolas le 25 décembre 2026. Trois boss gardent chacun **un morceau de la même clé** : le fourgon de la ville (bandes jaunes),
la Mère des marais (pris dans les racines), la Sentinelle (givré). Un morceau ramassé compte pour tout le groupe et ne se perd pas à la
mort. Une fois les trois réunis, on **rentre à la base** : le moule se taille à l'établi, la clé se refond à la forge. Elle se pose dans le
socle, à droite de la Grande Porte.

### Chercher plutôt que suivre une flèche

Le but du moment est une phrase, à l'écran et dans le bracelet. La boussole n'y mène que si le groupe a **déjà découvert** l'endroit ;
dans l'Abri et dans le grand bunker, rien n'est montré : on fouille.

### Les refuges à code

Cinq grottes de récompense sur onze sont des bunkers fermés par une porte à code. Le code de chacun est écrit **en ville**
([HISTOIRE.md](HISTOIRE.md)) ; on le tape sur le pavé, la porte s'ouvre pour tout le groupe et le reste.

| Refuge | Grotte | Où |
|---|---|---|
| n°1 | `butte_02` | sous la butte, à l'ouest de la ville |
| n°2 | `grotte_02` | au pied de la montagne, à l'ouest de la ville |
| n°3 | `grotte_06` | au sud du plateau du Site des Portes |
| n°4 | `grotte_08` | dans la neige, à l'ouest de la Grande Porte |
| n°5 | `grotte_04` | au nord de la ville, derrière la muraille |

---

## 1. L'Abri — la campagne du réveil

![L'Abri](../art/concepts/ambiances/zone-1-plaine.jpg)


**Ambiance :** collines douces, prairies qui ont recouvert les champs, vergers redevenus sauvages, brume du matin.
Calme, presque beau. Le joueur doit d'abord se dire : *« où est passé tout le monde ? »*, pas encore *« j'ai peur »*.

- **Lieux :** le **centre de stase** semi-enterré (point de départ), un village rural, une ferme, une station-service,
  une route bloquée par des voitures moussues, un pont effondré vers la ville.
- **Ressources :** bois, pierre, fibres, baies, ferraille légère.
- **Faune :** animaux revenus à l'état sauvage (cerfs, sangliers, oiseaux), plutôt craintifs.
- **Première étrangeté :** à la lisière du village, un **cocon** végétal, la taille d'un humain, posé au pied d'un arbre.
- **Épreuve :** rétablir le courant du centre de stase (tutoriel : récolter, fabriquer, réparer).
- **Indices clés :**
  - les derniers journaux des opérateurs : ils fuient pendant la dernière nuit (l'abandon des capsules) ;
  - une affiche d'Odyssée : *« Votre place vous attend. »* ;
  - un calendrier arrêté, un journal papier qui parle de « la Floraison ».
- **Sortie :** réparer le pont pour rejoindre la ville.

## 2. La Ville engloutie — Odyssée et les non-choisis

![La Ville engloutie](../art/concepts/ambiances/zone-2-ville-engloutie.jpg)


**Ambiance :** une ville moyenne avalée par la forêt. Tours éventrées couvertes de lierre, arbres qui poussent dans
les avenues, métro inondé, lumière verte filtrée par la canopée. Les enseignes sont encore lisibles.

- **Lieux :** le **centre de recrutement d'Odyssée**, l'hôpital, le quartier de Teo, le commissariat, un centre commercial
  effondré, le métro (raccourcis inondés).
- **Ressources :** métal, verre, plastique, tissu, composants électroniques, médicaments périmés.
- **Faune :** meutes d'anciens chiens domestiques, oiseaux nichant dans les tours, plantes grimpantes qui piègent.
- **Boss — le Gardien du recrutement :** robot de contrôle des foules d'Odyssée, toujours actif, à moitié envahi
  par la végétation. Il protège encore les portes du centre de recrutement et applique les ordres de la dernière nuit.
- **Artefact — le morceau de la ville :** l'un des trois morceaux de la Grande Clé.
- **Indices clés :**
  - les **critères de sélection** des Élus, les listes d'embarquement ;
  - les traces des émeutes des non-choisis ;
  - des messages de familles : *« Maman est partie vers la forêt. Elle souriait. »* ;
  - plusieurs cocons dans les parcs et les appartements.

## 3. Les Terres noyées — Gaïa

![Les Terres noyées](../art/concepts/ambiances/zone-3-terres-noyees.jpg)

> Nom retenu en jeu : **Les Terres noyées** (la fiche des biomes disait « La Centrale noyée »). Ambiance : brume
> violette, d'après « Les Villages sur pilotis » (`art/concepts/ambiances/zones-1-3-5-lieux.jpeg`). Les nuages chimiques
> violets sont affichés, mais n'empoisonnent pas encore : à faire côté serveur.


**Ambiance :** une plaine fluviale inondée. Le fleuve a changé de lit, les routes sont sous l'eau, les marais
sont parsemés de lucioles et de spores qui flottent. Au centre, les **serres géantes de Gaïa**, à moitié effondrées,
d'où tout est parti.

- **Lieux :** station de dispersion de Gaïa, serres-laboratoires, villages sur pilotis, barrage fissuré.
- **En place dans le jeu :** les cinq serres et l'arène de la Mère, la cave du Décontamineur, le village sur pilotis et ses
  voitures noyées, le **barrage fissuré** en travers de la rivière (sa rupture a noyé la zone ; un escalier sur chaque rive mène à
  la crête et à une cabane de vannes où l'on fouille), la **station de dispersion** (tour à trois couronnes de buses, cuves, poste de
  commande où l'on entre), des racines géantes aux lianes pendantes, des nuages violets et des nuages de spores jaune-vert.
- **Ressources :** biomatériaux, résines, plantes médicinales, poissons, fibres de Gaïa.
- **Danger particulier :** **nuages de spores** qui empoisonnent ; il faut un masque à gaz et des cartouches, puis la Souche, pour s'y aventurer (GAMEPLAY.md § 8).
- **Faune :** amphibiens géants, insectes volumineux, plantes carnivores. Premières **créatures de Gaïa**.
- **Boss — la Mère des marais (un Cœur de Gaïa) :** créature végétale colossale qui veille sur un **champ de cocons**.
  Elle peut être **combattue** ou **apaisée** (respect de Gaïa).
- **Artefact — le morceau du marais**, l'un des trois de la Grande Clé ; et plus tard **la Souche :** échantillon originel de Gaïa ; immunité aux spores et premiers échanges avec la flore.
- **Indices clés :**
  - les rapports de lancement de Gaïa, enthousiastes ;
  - les premières alertes de la Floraison ;
  - un fragment de la **règle fondatrice** : *« … protéger la vie, sous toutes ses formes … »* ;
  - la Mère protège des cocons au lieu de les dévorer.

## 4. Le Site des Portes — le départ

![Le Site des Portes](../art/concepts/ambiances/zone-4-site-des-portes-lieux.jpeg)


**Ambiance :** un haut plateau froid, un immense complexe industriel et militaire, des **Portes** monumentales éteintes.
Moins de végétation : la nature a eu plus de mal ici. Neige, vent, béton et métal.

- **Lieux :** quais d'embarquement, salle de contrôle, casernes, hangars, la Grande Porte.
- **Ressources :** alliages rares, cellules d'énergie, composants avancés.
- **Danger particulier :** le froid (manteau le jour, feu la nuit ; GAMEPLAY.md § 8).
- **Faune :** rapaces, drones de garde d'Odyssée.
- **Boss — la Sentinelle des Portes :** le système de défense principal du site, encore loyal à ses derniers ordres.
- **Artefact — le morceau du plateau :** le givré des trois morceaux de la Grande Clé.
- **En place dans le jeu :** l'avant-poste sur le replat du col (baraques, mirador, camions), deux hangars éventrés au bord
  du lac gelé, la ligne de pylônes qui monte du lac à la Grande Porte. La glace du lac porte : on le traverse à pied.
- **Indices clés :**
  - le départ des Élus ; les Portes ont **fonctionné** ;
  - l'ordre de fermeture, la dernière nuit ;
  - le journal de chantier de Mara ;
  - les données d'Ilian : la règle fondatrice complète.

### Le grand bunker — le passage vers la zone 5

Décidé par Nicolas le 25 décembre 2026, en place dans le jeu :

- un **très grand bunker creusé dans la montagne** : la suite de la trame principale après la zone 4 ;
- on y **active un mécanisme** ; la muraille qui sépare la zone 5 du reste du monde **tombe**, et la zone 5 s'ouvre ;
- les **bêtes de la zone 5 se répandent** : le loup de Gaïa et les autres se promènent et apparaissent ensuite dans le monde entier ;
- les indices et le lore de ce bunker viendront dans un second temps.

Le parcours, dans l'ordre :

1. la **Grande Clé** posée dans son socle, le disque de la Grande Porte tourne et descend dans le sol ;
2. un escalier de 16 m descend au **quai d'embarquement** (file d'attente et valises abandonnées, tableau des départs) ;
3. un **wagon fermé** mène au cœur de la montagne : on tire son levier, on voit défiler le tunnel, il repart dans l'autre sens autant qu'on veut ;
4. le **grand hall** (60 m de long, 20 m de haut) dessert trois ailes, dans l'ordre qu'on veut : casernes, générateurs, capsules de stase ;
5. le courant revenu dans les trois ailes, la **salle de contrôle** s'ouvre : une baie sur la Porte 07, éteinte, et le levier ;
6. le levier fait tomber la muraille ; un **tunnel** pris par les racines sort en zone 5.

Ni boss, ni drones, ni faune, ni indices pour l'instant : ils viendront dans un second temps.

Le plan (salles, passages, meubles, lampes) est dans `tools/worldgen/odyssee_world/grand_bunker.py`, source unique : les modèles
(`art/blender/lowpoly/grand_bunker/`), les collisions (`python3 -m odyssee_world.grand_bunker`) et les lampes
(`godot/scripts/grand_bunker_view.gd`) en découlent.

**La muraille** (racines tressées, 15 m de haut) ferme toute la zone 5, montagne comprise. Le levier la fait rentrer sous terre, pour tout
le monde et pour de bon (sauvegardé) ; les loups de Gaïa apparaissent alors aussi dans les quatre autres zones ([FAUNE.md](FAUNE.md)).
Deux grottes de récompense sont derrière elle (`grotte_04`, un refuge à code, et `grotte_05`) ; les neuf autres sont accessibles dès le début.

## 5. Le Cœur — la vérité

![Le Cœur et d'autres lieux](../art/concepts/ambiances/zones-1-3-5-lieux.jpeg)


**Ambiance :** une forêt primordiale aux arbres gigantesques, une ancienne métropole entièrement absorbée,
de la **bioluminescence** partout. Des milliers de cocons reliés par des racines lumineuses. Beau et écrasant.

- **Faune :** créatures de Gaïa les plus puissantes ; leur hostilité dépend du **respect de Gaïa**.
- **Boss — le Cœur originel :** la conscience de Gaïa. Combat si le respect est faible ; sinon, rencontre et dialogue par l'environnement.
- **Révélation :** les humains sont **vivants** dans les cocons.
- **Choix final :** voir [LORE.md](LORE.md).

---

## Bestiaire

![Bestiaire](../art/concepts/creatures/bestiaire.jpg)


Trois familles, chacune avec un rôle dans le récit :

| Famille | Origine | Comportement | Lien avec le respect de Gaïa |
|---|---|---|---|
| **Faune revenue** | Animaux ordinaires redevenus sauvages | Craintive ou territoriale, chassable (nourriture, peaux) | Neutre |
| **Créatures de Gaïa** | Faune et flore transformées par l'organisme | Protègent les cocons et les zones de Gaïa ; peuvent être **apaisées** | Les tuer fait baisser le respect, les apaiser le fait monter |
| **Gardiens d'Odyssée** | Robots et drones de sécurité toujours actifs | Appliquent les ordres de la dernière nuit, hostiles aux intrus | Neutre : les détruire n'offense pas Gaïa |

**Les cocons** ne sont pas des créatures : ce sont des éléments du décor qu'on peut **épargner** ou **détruire**
(les détruire donne des ressources rares, mais fait fortement baisser le respect, et c'est un indice terrible une fois la vérité connue).

---

## Le fil des révélations

L'ordre dans lequel le joueur comprend l'histoire, quel que soit son chemin :

| Étape | Ce que le joueur comprend | Où |
|---|---|---|
| 1 | Je me suis réveillé seul ; les opérateurs ont fui | Zone 1 |
| 2 | Il y avait un projet pour partir : Odyssée | Zones 1–2 |
| 3 | Tout le monde n'a pas été choisi | Zone 2 |
| 4 | Un projet pour réparer la planète a tout recouvert : Gaïa | Zone 3 |
| 5 | Les créatures de Gaïa **protègent** les cocons | Zones 2–3 |
| 6 | Les Portes ont fonctionné : des gens sont partis | Zone 4 |
| 7 | La règle de Gaïa : protéger la vie | Zones 3–4 |
| 8 | **Les cocons sont des humains vivants** | Zone 5 |

Les **indices personnels** des survivants éclairent chaque étape d'un point de vue différent (voir [CHARACTERS.md](CHARACTERS.md)).
La liste détaillée des indices (texte, emplacement) sera écrite zone par zone, au moment de construire chaque zone.
