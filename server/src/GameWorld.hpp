#pragma once

#include "ConnectedPlayer.hpp"
#include "Crafting.hpp"
#include "InputQueue.hpp"
#include "Inventory.hpp"
#include "PlayerComponents.hpp"
#include "Vitals.hpp"
#include "boss/BossLair.hpp"
#include "death/DroppedBags.hpp"
#include "ecs/Registry.hpp"
#include "exploration/Explorer.hpp"
#include "exploration/WorldMap.hpp"
#include "fauna/FaunaField.hpp"
#include "persistence/WorldSave.hpp"
#include "quest/QuestLog.hpp"
#include "quest/WagonRide.hpp"
#include "resources/ResourceField.hpp"
#include "sky/Sky.hpp"
#include "stations/StationField.hpp"
#include "story/ClueField.hpp"
#include "story/ClueReading.hpp"
#include "story/Journal.hpp"
#include "story/SurvivorRoster.hpp"
#include "survival/Exposure.hpp"
#include "survival/Notebook.hpp"

#include "odyssee/core/Config.hpp"
#include "odyssee/data/ResourceCatalog.hpp"
#include "odyssee/net/ControlMessages.hpp"
#include "odyssee/net/GameMessages.hpp"
#include "odyssee/sim/Movement.hpp"
#include "odyssee/sim/ObstacleTerrain.hpp"
#include "odyssee/sim/Terrain.hpp"
#include "odyssee/world/WorldFile.hpp"

#include <array>
#include <cstdint>
#include <functional>
#include <map>
#include <memory>
#include <optional>
#include <set>
#include <span>
#include <string>
#include <string_view>
#include <utility>
#include <vector>

namespace odyssee::server {

/// L'état de vérité du monde, côté serveur.
///
/// Où apparaissent les joueurs : en 1/256 m, et cap quantifié (net::quantizeYaw).
struct SpawnPoint {
    std::array<std::int32_t, 3> position{};
    std::uint16_t yaw = 0;
};

/// Les entités du monde vivent dans un ECS (ecs::Registry, T043) ; pour l'instant, ce sont les
/// joueurs connectés (composants PlayerControl et Motion), déplacés par la simulation partagée
/// (sim::step, la même que la prédiction du client) sur le sol et les murs de la carte (T041).
class GameWorld {
  public:
    /// Sans carte : sol plat provisoire (sim/ProvisionalGround.hpp), apparition dans la salle des
    /// capsules du centre de stase.
    GameWorld();
    /// Sur une carte : son sol et ses murs (le client doit charger la même), et son point
    /// d'apparition.
    GameWorld(std::unique_ptr<const sim::Terrain> terrain, SpawnPoint spawn,
              std::uint64_t worldFingerprint = 0);

    /// Empreinte de la carte (world::fingerprintOf), annoncée aux joueurs ; 0 sans carte.
    [[nodiscard]] std::uint64_t worldFingerprint() const { return _worldFingerprint; }

    /// Fait correspondre les joueurs du monde à ceux qui sont connectés : ajoute les nouveaux
    /// (au point d'apparition), retire ceux qui sont partis. Une place dont la génération a
    /// changé est occupée par une autre connexion : le joueur réapparaît, sans rien garder de
    /// l'ancien (position, inputs en attente, dernier input appliqué).
    void syncPlayers(std::span<const ConnectedPlayer> connected);

    /// Inputs reçus d'un joueur (ignorés s'il n'est pas dans le monde).
    void receiveInputs(net::PlayerId player, const net::InputBatch& batch);

    /// Objets et recettes du jeu (data/, T046). Sans catalogue, aucun objet n'existe.
    void useCatalog(data::Catalog catalog) { _catalog = std::move(catalog); }
    [[nodiscard]] const data::Catalog& catalog() const { return _catalog; }

    /// Ce que reçoit un joueur à sa toute première arrivée (clés d'objets). Au démarrage.
    void setStartingItems(std::vector<std::string> keys) { _startingItems = std::move(keys); }

    /// Demande fiable d'un joueur (déplacer un objet de l'inventaire…), vérifiée par le serveur.
    void receiveRequest(net::PlayerId player, const net::GameEvent& request);

    /// Donne des objets à un joueur (récolte, artisanat…). Renvoie ce qui n'a pas trouvé de place.
    std::uint16_t giveItem(net::PlayerId player, data::ItemId item, std::uint16_t count);

    /// L'inventaire d'un joueur s'il a changé depuis le dernier appel (à lui renvoyer), sinon rien.
    [[nodiscard]] std::optional<net::InventoryContents> takeInventoryUpdate(net::PlayerId player);

    /// Les autres événements à envoyer à un joueur (réponses d'artisanat…), depuis le dernier
    /// appel.
    [[nodiscard]] std::vector<net::GameEvent> takeEvents(net::PlayerId player);

    /// Inventaire d'un joueur (tests, outils), s'il est dans le monde.
    [[nodiscard]] const Inventory* inventoryOf(net::PlayerId player) const;

    /// Inputs manquants devinés d'affilée, au plus (200 ms). Voir step().
    static constexpr std::uint32_t kMaxGuessedInputs = 4;

    /// À partir de ce nombre d'inputs en attente, le joueur en rattrape un par tick (voir step()).
    static constexpr std::size_t kCatchUpBacklog = 3;

    /// Avance d'un tick : **chaque** joueur est simulé, qu'un input soit arrivé ou non (sinon
    /// un client qui se tait resterait suspendu en l'air, à l'abri de la gravité).
    ///
    /// - Un input en attente : il est appliqué. S'il en reste encore kCatchUpBacklog ou plus
    ///   (retard accumulé pendant une coupure), un second est appliqué dans le même tick : le
    ///   serveur rattrape le client au lieu de garder ce retard pour toujours.
    /// - Aucun, mais le joueur en a déjà envoyé : le tick manquant est **deviné** en rejouant le
    ///   dernier input, et compté comme traité (lastProcessedInput avance). S'il arrive plus
    ///   tard, il est ignoré : le serveur reste aligné sur les ticks du client, qui corrige sa
    ///   prédiction si l'input deviné n'était pas le bon.
    /// - Au-delà de kMaxGuessedInputs d'affilée, ou avant le tout premier input : input neutre
    ///   (aucune touche, même orientation), sans avancer les ticks du client.
    ///
    /// Puis les besoins vitaux ; un joueur à 0 de vie meurt (T052) : son inventaire reste dans un
    /// sac sur place, il réapparaît au point de repos. On ramasse un sac en passant dessus.
    void step();

    /// Ressources récoltables (T044) : `types` (data/resources.txt), placées autour du point
    /// d'apparition par un tirage déterministe (resources/ResourceScatter.hpp), plus le loot des
    /// grottes (setLootMarkers). Renvoie le nombre de ressources créées. Une seule fois, au
    /// démarrage.
    std::size_t addResources(data::ResourceCatalog types, const ScatterSettings& settings);
    /// Marqueurs de loot de la carte (caisses et filons des grottes, voir CaveLoot), posés par
    /// addResources à la suite des ressources dispersées.
    void setLootMarkers(std::vector<world::Marker> markers) { _lootMarkers = std::move(markers); }
    /// Même chose à des places données (tests ; plus tard, les marqueurs de la carte).
    std::size_t addResources(data::ResourceCatalog types, std::span<const PlacedResource> placed);

    /// Graine du tirage des bonus de récolte (ResourceField::seedLoot).
    void seedLoot(std::uint64_t seed) { _resources.seedLoot(seed); }

    [[nodiscard]] const ResourceField& resources() const { return _resources; }
    /// État d'une ressource par son numéro réseau (tests, outils), si elle existe.
    [[nodiscard]] std::optional<ResourceNode> resourceNode(net::EntityId id) const;

    /// Ce que voit `player` : tous les joueurs, puis les ressources proches de lui (dans la limite
    /// de kMaxSnapshotEntities), son dernier input appliqué et ses besoins vitaux.
    [[nodiscard]] net::Snapshot snapshotFor(net::PlayerId player, net::Tick serverTick) const;

    /// État de mouvement complet d'un joueur (tests, outils), s'il est dans le monde.
    [[nodiscard]] std::optional<sim::PlayerState> motionOf(net::PlayerId player) const;

    /// Besoins vitaux d'un joueur (T051), s'il est dans le monde.
    [[nodiscard]] std::optional<Vitals> vitalsOf(net::PlayerId player) const;
    /// Remplace les besoins vitaux d'un joueur (tests, outils, sauvegarde).
    void setVitals(net::PlayerId player, const Vitals& vitals);

    /// Sacs laissés à la mort des joueurs (T052).
    [[nodiscard]] const DroppedBags& bags() const { return _bags; }
    /// Contenu d'un sac par son numéro réseau (tests, outils), s'il existe.
    [[nodiscard]] std::optional<BagContents> bagContents(net::EntityId id) const;

    /// L'histoire (data/story.txt, T049) : survivants, et indices posés autour du point
    /// d'apparition. Au démarrage, avant load() et l'arrivée des joueurs. Renvoie le nombre
    /// d'indices posés.
    std::size_t useStory(data::StoryCatalog story);
    [[nodiscard]] const data::StoryCatalog* story() const { return _story ? &*_story : nullptr; }
    [[nodiscard]] const Journal& journal() const { return _journal; }
    [[nodiscard]] const SurvivorRoster& survivors() const { return _roster; }
    /// Le survivant d'un joueur (T049), s'il est dans le monde et en a choisi un.
    [[nodiscard]] std::optional<data::SurvivorId> survivorOf(net::PlayerId player) const;

    /// La carte commune du monde (T074) et les souvenirs non reportés d'un joueur (tests, outils).
    [[nodiscard]] const WorldMap& worldMap() const { return _worldMap; }
    [[nodiscard]] std::optional<std::set<net::MapChunk>> pendingMapOf(net::PlayerId player) const;
    /// Pose la table de cartographie de l'abri (T074), près du point d'apparition. Au démarrage.
    void addShelterMapTable() { _stations.placeShelterTable(_registry, *_terrain, _spawn.position); }
    /// Les postes posés (tests, outils), et le contenu du coffre qu'un joueur a ouvert.
    [[nodiscard]] std::vector<data::PlacedStation> placedStations() const {
        return _stations.placed(_registry);
    }
    /// Zone de départ dessinée d'emblée : les carrés à moins de kStartZoneChunks du point
    /// d'apparition (5 × 5 carrés, 320 m de côté).
    static constexpr std::int16_t kStartZoneChunks = 2;

    /// Température et gaz de la carte. Au démarrage ; sans : un climat doux et sain partout.
    void setClimate(world::Climate climate) { _climate = std::move(climate); }
    /// Le ciel (docs/GAMEPLAY.md § 8) ; setSky : tests et outils.
    [[nodiscard]] const Sky& sky() const { return _sky; }
    void setSky(const Sky& sky) { _sky = sky; }
    /// Ce qu'un joueur subit de l'air, et ses besoins tels qu'il les voit.
    [[nodiscard]] std::optional<Exposure> exposureOf(net::PlayerId player) const;
    [[nodiscard]] net::OwnVitals ownVitalsOf(net::PlayerId player) const;

    /// Pose les boss de la carte (marqueurs MarkerKind::Boss, docs/BOSS.md). Au démarrage. Pour
    /// l'instant, seule la Sentinelle des Portes existe : les autres marqueurs sont ignorés.
    void addBosses(std::span<const world::Marker> markers);
    [[nodiscard]] const std::vector<BossLair>& bosses() const { return _bosses; }

    /// Mécanismes de la trame (marqueurs MarkerKind::Mechanism), et ce qu'elle ferme (MarkerKind::Barrier). Au démarrage.
    void setMechanisms(std::span<const world::Marker> markers) { _quest.setPlaces(markers); }
    void setBarriers(std::vector<world::Marker> markers);
    [[nodiscard]] const QuestLog& quest() const { return _quest; }

    /// Marqueurs près desquels les indices sont posés (data/story.txt, « place »). Avant useStory.
    void setPlaces(std::vector<world::Marker> markers) { _places = std::move(markers); }

    /// Territoires des animaux (marqueurs MarkerKind::Herd), peuplés par addAnimals (docs/FAUNE.md).
    void setTerritories(std::vector<world::Marker> markers) { _territories = std::move(markers); }
    /// Au démarrage, après setTerritories. Renvoie le nombre de territoires peuplés.
    std::size_t addAnimals(data::CreatureCatalog kinds);
    [[nodiscard]] const FaunaField& fauna() const { return _fauna; }

    /// Partie d'essai : les joueurs apparaissent en (x, y) mètres, armés et soignés (kTrialKit).
    void startTrialAt(double x, double y);
    /// Étapes déjà franchies (quest::keyOf), ou boss dont le morceau de clé est au sol à côté.
    void startTrialQuest(std::span<const std::string> steps);

    /// Tout ce qui doit survivre à un redémarrage (T053) : les joueurs (connectés ou partis,
    /// retrouvés par leur nom), l'état des ressources et les sacs au sol.
    [[nodiscard]] WorldSave save() const;
    /// Reprend une sauvegarde, au démarrage, après addResources. Les joueurs la retrouvent à leur
    /// connexion. Si la carte a changé depuis, ils gardent inventaire et besoins mais repartent
    /// du point d'apparition ; ressources et sacs (liés à l'ancienne carte) sont oubliés.
    void load(const WorldSave& save);

    [[nodiscard]] bool hasPlayer(net::PlayerId player) const;
    [[nodiscard]] std::size_t playerCount() const;

  private:
    void stepPlayer(PlayerControl& control, Motion& motion) const;
    void catchUp(PlayerControl& control, Motion& motion) const;
    void apply(PlayerControl& control, Motion& motion, const net::InputCommand& command,
               net::Tick tick) const;
    void useHeldItem(const PlayerControl& control, Vitals& vitals, Inventory& inventory);
    /// Touche E sans objet utile en main, au bord de l'eau : remplir la gourde, ou boire.
    void useWater(const PlayerControl& control, Vitals& vitals, Inventory& inventory);
    /// Pose au sol ce qui n'a pas tenu dans les inventaires pendant ce tick.
    void dropSpares();
    void craftFor(const PlayerControl& control, Crafting& crafting, Inventory& inventory);
    void harvestWith(const PlayerControl& control, const Motion& motion, Harvester& harvester);
    /// Prévient les joueurs qui voient cette ressource qu'elle vient d'être frappée.
    void announceStrike(net::EntityId resource, const PlayerControl& striker, const Motion& where);
    /// Dit aux autres joueurs qui a changé d'apparence (survivant, objet tenu).
    void announceLooks();
    void greetLooks(net::PlayerId player);
    [[nodiscard]] net::PlayerLook lookOf(const PlayerControl& control) const;
    void killStarved();
    // Boss (GameWorldBoss.cpp).
    void stepBosses();
    void stepLair(BossLair& lair, std::span<const Fighter> fighters);
    [[nodiscard]] std::vector<Fighter> fightersAround(const Spot& center, double radius) const;
    void receiveBlow(const Blow& blow, const Spot& attacker);
    [[nodiscard]] bool isMasked(net::PlayerId player) const;
    void crowdOut(const Boss& boss, const Fighter& fighter);
    void refreshEnclosures();
    void tellHealth(BossLair& lair);
    void tellArena(BossLair& lair);
    void dropSpoils(const BossLair& lair);
    // Trame principale (GameWorldQuest.cpp).
    [[nodiscard]] Spot relicSpotNear(const Spot& loot, double awayFromBoss) const;
    void dropRelicOf(std::string_view boss, const Spot& loot, double awayFromBoss);
    void useMechanism(net::PlayerId player, std::uint8_t rank);
    void enterCode(net::PlayerId player, const net::EnterCode& typed);
    [[nodiscard]] bool payFor(net::PlayerId player, const quest::Mechanism& mechanism);
    void departWagon(std::uint8_t rank);
    void stepWagons();
    void arrive(const WagonRide& ride);
    void openPassages();
    void finishQuestCraft(net::PlayerId player, quest::Milestone step);
    void announceMilestone(net::PlayerId player, quest::Milestone step);
    void greetQuest(net::PlayerId player);
    void tellAll(const net::GameEvent& event);
    void saveQuest(WorldSave& save) const;
    void loadQuest(const WorldSave& save, bool sameMap);
    // Animaux (GameWorldFauna.cpp).
    void stepAnimals();
    void hitAnimals(const PlayerControl& control, const Motion& motion,
                    const data::AttackDef& attack);
    void carve(const PlayerControl& control, Animal& carcass, bool blade);
    void stepCarving();
    void giveSpoils(const Animal& carcass);
    // Coups des joueurs (GameWorldFight.cpp).
    void fightWith(const PlayerControl& control, const Motion& motion, WeaponArm& arm);
    bool isReloading(const PlayerControl& control, const Motion& motion, Magazines& magazines,
                     const data::ItemDef* held);
    void hitBosses(const PlayerControl& control, const Motion& motion,
                   const data::AttackDef& attack);
    void sendAround(const Spot& center, double radius, const net::GameEvent& event);
    [[nodiscard]] static bool isHoldingPrimary(const PlayerControl& control);
    void giveTrialKit(net::PlayerId player);
    // Ciel, air et sommeil (GameWorldSky.cpp).
    void stepSky();
    void tellSky(bool leap);
    void stepExposure();
    [[nodiscard]] bool isByFire(const std::array<std::int32_t, 3>& feet) const;
    net::StationOutcome lieDown(net::PlayerId player);
    [[nodiscard]] bool isInBed(net::PlayerId player) const;
    void wakeUpAtDawn();
    // Carnet de survie (GameWorldNotes.cpp).
    template <typename Use> auto withSubjects(net::NoteKind kind, Use use) const;
    void note(net::PlayerId player, net::NoteKind kind, std::uint16_t subject);
    void greetNotes(net::PlayerId player);
    [[nodiscard]] std::vector<SavedNote> savedNotes(const Notebook& notebook) const;
    [[nodiscard]] Notebook notebookFrom(const std::vector<SavedNote>& saved) const;
    // Postes posés par les joueurs (GameWorldStations.cpp).
    void stepStations();
    void buildWith(net::PlayerId player);
    [[nodiscard]] std::optional<data::StationKind> heldStation(const PlayerControl& control,
                                                               const Inventory& inventory) const;
    net::StationOutcome placeStation(net::PlayerId player, data::StationKind kind);
    [[nodiscard]] bool isOnSomeone(const data::PlacedStation& station, net::PlayerId builder) const;
    void pickUpStation(net::PlayerId player);
    void useStation(net::PlayerId player, net::EntityId id);
    void forgetRestAt(const std::array<std::int32_t, 3>& bag);
    [[nodiscard]] ChestSlots* openChestOf(net::PlayerId player);
    void moveChestItem(net::PlayerId player, const net::MoveChestItem& move);
    void sendChest(net::PlayerId player);
    void closeChest(net::PlayerId player);
    [[nodiscard]] bool isNearStation(net::PlayerId player, data::Station station) const;
    void saveStations(WorldSave& save) const;
    void loadStations(const std::vector<SavedStation>& saved);
    void startCraftFor(net::PlayerId player, std::uint16_t recipe);
    void announceCraft(const net::PlayerCrafting& craft);
    void refreshObstacles();
    void explore(const PlayerControl& control, const Motion& motion, Explorer& explorer);
    void reportMap(const PlayerControl& control, Explorer& explorer);
    void greetMap(net::PlayerId player);
    void sendTo(net::PlayerId player, std::vector<net::MapChunks> events);
    void greetStory(net::PlayerId player);
    void chooseSurvivor(net::PlayerId player, data::SurvivorId survivor);
    void readAimedClue(const PlayerControl& control, const Motion& motion);
    void recordReading(const PlayerControl& control, const data::ClueDef& clue,
                       const ClueReading& reading);
    void sendStatusToAll();
    [[nodiscard]] net::SurvivorStatus statusFor(const PlayerControl& control, bool awakening) const;
    [[nodiscard]] bool visibleTo(const JournalRecord& record,
                                 std::optional<data::SurvivorId> reader) const;
    [[nodiscard]] bool clueReadBy(data::ClueId clue, std::optional<data::SurvivorId> reader) const;
    void loadStory(const WorldSave& save);
    void saveStory(WorldSave& save) const;
    void die(ecs::Entity entity);
    void pickUpBags();
    /// La place d'un joueur autour du point d'apparition, posée sur le sol.
    [[nodiscard]] std::array<std::int32_t, 3> spawnSpotOf(net::PlayerId player) const;
    void spawn(const ConnectedPlayer& player);
    void despawn(net::PlayerId player);
    [[nodiscard]] bool nameInUse(const std::string& name) const;
    /// Ce qu'on garde d'un joueur ; rien s'il n'est pas sauvegardé (nom pris par un autre).
    [[nodiscard]] std::optional<SavedPlayer> capturePlayer(ecs::Entity entity) const;
    void restorePlayer(ecs::Entity entity, const SavedPlayer& saved);
    void loadResources(const std::vector<SavedResource>& saved);
    [[nodiscard]] bool sameResourceTypes(const std::vector<SavedResource>& saved) const;
    [[nodiscard]] const PlayerControl* controlOf(net::PlayerId player) const;
    [[nodiscard]] const Motion* motionComponentOf(net::PlayerId player) const;
    [[nodiscard]] Inventory* mutableInventoryOf(net::PlayerId player);

    std::unique_ptr<const sim::Terrain> _terrain;
    /// La carte plus les ressources pleines (troncs, rochers) : ce que les joueurs heurtent.
    /// Mis à jour à chaque tick, avant de faire avancer les joueurs.
    sim::ObstacleTerrain _movement;
    SpawnPoint _spawn;
    std::vector<world::Marker> _lootMarkers;
    std::uint64_t _worldFingerprint = 0;
    data::Catalog _catalog;
    std::vector<std::string> _startingItems;
    /// Ce qui n'a pas tenu dans un inventaire, par joueur (voir dropSpares).
    std::vector<std::pair<net::PlayerId, data::ItemStack>> _spares;
    /// Événements en attente d'envoi, par joueur (voir takeEvents).
    std::array<std::vector<net::GameEvent>, kMaxPlayers> _outbox;
    /// L'apparence de chaque joueur, telle que les autres la connaissent.
    std::array<std::optional<net::PlayerLook>, kMaxPlayers> _looks;
    ecs::Registry _registry;
    /// L'entité de chaque joueur connecté, par numéro de joueur.
    std::array<std::optional<ecs::Entity>, kMaxPlayers> _players;
    ResourceField _resources; ///< arbres, rochers… (T044)
    std::vector<BossLair> _bosses; ///< boss et leur tanière (docs/BOSS.md)
    QuestLog _quest; ///< trame principale (docs/ZONES.md)
    std::vector<world::Marker> _barrierMarkers;
    std::vector<WagonRide> _rides;
    std::vector<world::Marker> _territories;
    FaunaField _fauna; ///< animaux (docs/FAUNE.md)
    bool _trial = false;           ///< partie d'essai (startTrialAt)
    DroppedBags _bags;        ///< sacs laissés à la mort (T052)
    std::optional<data::StoryCatalog>
        _story;             ///< l'histoire (T049) ; sans : ni indices ni survivants
    std::vector<world::Marker> _places;
    ClueField _clues;       ///< indices posés dans le monde
    Journal _journal;       ///< journal commun du monde
    SurvivorRoster _roster; ///< qui incarne quel survivant
    WorldMap _worldMap;     ///< carte commune (T074)
    StationField _stations; ///< établis, coffres, table de l'abri…
    /// Le coffre ouvert par chaque joueur (numéro réseau).
    std::array<std::optional<net::EntityId>, kMaxPlayers> _openChests;
    Sky _sky;
    world::Climate _climate;
    /// Où chaque joueur s'est couché cette nuit.
    std::array<std::optional<std::array<std::int32_t, 3>>, kMaxPlayers> _beds;
    /// Joueurs sauvegardés qui ne sont pas connectés, par nom (T053).
    std::map<std::string, SavedPlayer, std::less<>> _absent;
};

} // namespace odyssee::server
