#pragma once

#include "odyssee/core/Config.hpp"

#include <array>
#include <cstddef>
#include <cstdint>
#include <optional>
#include <span>
#include <string>
#include <variant>
#include <vector>

namespace odyssee::net {

/// Événements de jeu, envoyés sur le canal fiable ordonné (docs/NETWORK.md) : ce qui doit arriver,
/// et dans l'ordre, mais pas à chaque tick : l'inventaire (T045), l'artisanat (T047), la mort
/// (T052), les survivants et le journal (T049), la carte (T074).

using odyssee::kHotbarSlots;
using odyssee::kInventorySlots;

/// Une case : un objet (indice du catalogue, data::ItemId) et sa quantité. 0 = case vide.
struct InventorySlot {
    std::uint16_t item = 0;
    std::uint16_t count = 0;

    friend bool operator==(const InventorySlot&, const InventorySlot&) = default;
};

/// Serveur → client : tout l'inventaire du joueur, envoyé à chaque changement (100 octets).
struct InventoryContents {
    std::array<InventorySlot, kInventorySlots> slots{};

    friend bool operator==(const InventoryContents&, const InventoryContents&) = default;
};

/// Client → serveur : déplacer le contenu d'une case vers une autre (échange, ou regroupement
/// d'une même pile). Le serveur vérifie et renvoie l'inventaire tel qu'il est vraiment.
struct MoveItem {
    std::uint8_t from = 0;
    std::uint8_t to = 0;

    friend bool operator==(const MoveItem&, const MoveItem&) = default;
};

/// Client → serveur : fabriquer la recette de rang `recipe` (data/recipes.txt, T047).
struct CraftRequest {
    std::uint16_t recipe = 0;

    friend bool operator==(const CraftRequest&, const CraftRequest&) = default;
};

/// Ce que devient une demande de fabrication. Valeurs figées (lues par d'autres versions).
enum class CraftOutcome : std::uint8_t {
    Started = 1,            ///< ingrédients pris ; finie dans `ticks`
    Done = 2,               ///< résultat ajouté à l'inventaire
    Busy = 3,               ///< une autre fabrication est en cours
    NeedStation = 4,        ///< il faut un établi ou une forge
    MissingIngredients = 5, ///< pas assez d'ingrédients
    UnknownRecipe = 6,
};

/// Serveur → client : réponse à une demande, puis fin de la fabrication.
struct CraftStatus {
    std::uint16_t recipe = 0;
    CraftOutcome outcome = CraftOutcome::Started;
    std::uint16_t ticks = 0; ///< durée de la fabrication (Started), sinon 0

    friend bool operator==(const CraftStatus&, const CraftStatus&) = default;
};

/// Serveur → client : le joueur est mort (T052) et réapparaît au point de repos. `bag` est le
/// numéro d'entité du sac laissé sur place avec son inventaire, 0 s'il n'avait rien à laisser.
struct PlayerDied {
    std::uint16_t bag = 0;

    friend bool operator==(const PlayerDied&, const PlayerDied&) = default;
};

/// Pas de survivant (data/story.txt) : valeur réservée des champs « survivant ».
inline constexpr std::uint8_t kNoSurvivor = 0xFF;

/// Client → serveur : incarner ce survivant (rang dans data/story.txt), s'il est libre (T049).
struct ChooseSurvivor {
    std::uint8_t survivor = 0;

    friend bool operator==(const ChooseSurvivor&, const ChooseSurvivor&) = default;
};

/// Serveur → client : son survivant (kNoSurvivor tant qu'il n'en a pas choisi), ceux déjà pris
/// dans ce monde (bit n = survivant n), et s'il vient de se réveiller (écran de la capsule).
struct SurvivorStatus {
    std::uint8_t yours = kNoSurvivor;
    std::uint8_t taken = 0;
    bool awakening = false;

    friend bool operator==(const SurvivorStatus&, const SurvivorStatus&) = default;
};

/// Quelle version d'un indice le journal contient.
enum class ClueVersion : std::uint8_t {
    Full = 1,    ///< le texte complet (et, pour un indice personnel lu par son survivant, le souvenir)
    Generic = 2, ///< indice personnel dont le survivant n'est joué par personne
};

/// Serveur → client : un indice entre dans son journal (rang dans data/story.txt), et qui l'a
/// trouvé. Tout le journal est renvoyé ainsi à la connexion.
struct JournalEntry {
    std::uint16_t clue = 0;
    ClueVersion version = ClueVersion::Full;
    std::uint8_t finder = kNoSurvivor; ///< survivant qui l'a lu

    friend bool operator==(const JournalEntry&, const JournalEntry&) = default;
};

/// Serveur → client : cet indice personnel appartient à un autre survivant, joué dans ce monde.
struct ClueLocked {
    std::uint16_t clue = 0;
    std::uint8_t owner = 0; ///< survivant qui saurait le lire

    friend bool operator==(const ClueLocked&, const ClueLocked&) = default;
};

/// Un carré de carte de kMapChunkMeters de côté (T074), en coordonnées de carré : x vers l'est,
/// y vers le sud, (0, 0) au coin nord-ouest du monde.
struct MapChunk {
    std::int16_t x = 0;
    std::int16_t y = 0;

    friend auto operator<=>(const MapChunk&, const MapChunk&) = default;
};

inline constexpr std::int32_t kMapChunkMeters = 64;
/// Carrés par événement MapChunks : un lot tient largement dans un paquet.
inline constexpr std::size_t kMaxMapChunksPerEvent = 200;

/// Les deux couches de la carte d'un joueur.
enum class MapLayer : std::uint8_t {
    Shared = 1,  ///< la carte commune du monde, reportée aux tables de cartographie
    Pending = 2, ///< ses souvenirs : vus en marchant, pas encore reportés
};

/// Serveur → client : des carrés de carte à ajouter à une couche ; `reset` vide d'abord la couche
/// (à la connexion, et quand ses souvenirs viennent d'être reportés).
struct MapChunks {
    MapLayer layer = MapLayer::Shared;
    bool reset = false;
    std::vector<MapChunk> chunks; ///< au plus kMaxMapChunksPerEvent

    friend bool operator==(const MapChunks&, const MapChunks&) = default;
};

/// Serveur → client : un joueur vient de frapper cette ressource (arbre, rocher, armoire…). Envoyé à
/// ceux qui la voient, pour l'animation ; le gain, lui, passe par InventoryContents.
struct ResourceStruck {
    std::uint16_t resource = 0; ///< numéro d'entité (GameMessages.hpp, kFirstResourceEntity)
    std::uint8_t player = 0;    ///< qui a frappé

    friend bool operator==(const ResourceStruck&, const ResourceStruck&) = default;
};

/// PlayerLook::held quand le joueur a les mains vides (0 est un vrai objet).
inline constexpr std::uint16_t kEmptyHands = 0xFFFF;

/// Serveur → client : à quoi ressemble un autre joueur : son survivant (kNoSurvivor : aucun), l'objet
/// qu'il tient (kEmptyHands : aucun) et son pseudo. Envoyé à son arrivée puis à chaque changement.
struct PlayerLook {
    std::uint8_t player = 0;
    std::uint8_t survivor = kNoSurvivor;
    std::uint16_t held = kEmptyHands;
    bool masked = false; ///< porte son masque à gaz
    std::string name;

    friend bool operator==(const PlayerLook&, const PlayerLook&) = default;
};

/// Serveur → client : la vie d'un boss que le joueur combat, à chaque changement ; `health` à 0 : il est
/// vaincu. `maxHealth` à 0 : le combat est fini sans vainqueur (il est retourné dormir).
struct BossStatus {
    std::uint16_t boss = 0; ///< numéro d'entité (GameMessages.hpp, kFirstBossEntity)
    std::uint16_t health = 0;
    std::uint16_t maxHealth = 0;

    friend bool operator==(const BossStatus&, const BossStatus&) = default;
};

/// Ce que donne un coup porté à un boss.
enum class BossHitKind : std::uint8_t {
    Armor = 1,  ///< sur le blindage : peu de dégâts
    Weak = 2,   ///< dans le point faible
    Shield = 3, ///< arrêté par le bouclier : aucun dégât
};

/// Serveur → client : un joueur vient de toucher ce boss (étincelles, son, geste).
struct BossHit {
    std::uint16_t boss = 0;
    std::uint8_t player = 0;
    BossHitKind kind = BossHitKind::Armor;
    std::uint16_t damage = 0;

    friend bool operator==(const BossHit&, const BossHit&) = default;
};

/// Serveur → client : le joueur vient de perdre `damage` PV, d'un coup venu du cap `from`
/// (quantizeYaw, du joueur vers l'attaquant).
struct PlayerHurt {
    std::uint8_t damage = 0;
    std::uint16_t from = 0;

    friend bool operator==(const PlayerHurt&, const PlayerHurt&) = default;
};

/// Serveur → client : un joueur vient de tirer avec cette arme (son, trait), touché ou non.
struct WeaponFired {
    std::uint8_t player = 0;
    std::uint16_t item = 0;

    friend bool operator==(const WeaponFired&, const WeaponFired&) = default;
};

/// Client → serveur : se servir d'un poste à portée : ouvrir un coffre, dormir dans un sac de couchage.
/// `station` à 0 : refermer le coffre ouvert.
struct UseStation {
    std::uint16_t station = 0; ///< numéro d'entité (GameMessages.hpp, kFirstStationEntity)

    friend bool operator==(const UseStation&, const UseStation&) = default;
};

/// Client → serveur : déplacer une case entre l'inventaire et le coffre ouvert. Cases numérotées à la
/// suite : l'inventaire (0 à kInventorySlots - 1), puis le coffre.
struct MoveChestItem {
    std::uint8_t from = 0;
    std::uint8_t to = 0;

    friend bool operator==(const MoveChestItem&, const MoveChestItem&) = default;
};

/// Cases d'un coffre au plus (égal à data::kMaxChestSlots, vérifié côté serveur).
inline constexpr std::size_t kMaxChestEventSlots = 30;

/// Serveur → client : le contenu du coffre ouvert, à l'ouverture puis à chaque changement.
/// `station` à 0 (et aucune case) : le coffre s'est refermé.
struct ChestContents {
    std::uint16_t station = 0;
    std::vector<InventorySlot> slots; ///< au plus kMaxChestEventSlots

    friend bool operator==(const ChestContents&, const ChestContents&) = default;
};

/// Ce qui arrive à un poste. Valeurs figées.
enum class StationOutcome : std::uint8_t {
    Placed = 1,
    PickedUp = 2,
    NoSpot = 3,   ///< pas de place ici
    TooMany = 4,  ///< le monde a déjà son plafond de postes
    NotEmpty = 5, ///< coffre à vider avant de le reprendre
    BagFull = 6,  ///< pas de place dans le sac pour le reprendre
    RestSet = 7,  ///< on réapparaîtra ici
    Waiting = 8,  ///< couché ; la nuit passera quand tous dormiront
    Slept = 9,    ///< tout le monde a dormi : c'est le matin
};

/// Serveur → client : réponse à un geste du joueur sur un poste.
struct StationNotice {
    std::uint8_t kind = 0; ///< data::StationKind
    StationOutcome outcome = StationOutcome::Placed;

    friend bool operator==(const StationNotice&, const StationNotice&) = default;
};

/// Serveur → client : un autre joueur, tout près, commence cette fabrication (geste, bruit).
struct PlayerCrafting {
    std::uint8_t player = 0;
    std::uint16_t recipe = 0; ///< rang dans data/recipes.txt
    std::uint16_t ticks = 0;  ///< durée

    friend bool operator==(const PlayerCrafting&, const PlayerCrafting&) = default;
};

/// Serveur → client : un joueur, tout près ou soi-même, recharge l'arme qu'il tient. Changer d'objet
/// l'interrompt, sans autre message.
struct WeaponReload {
    std::uint8_t player = 0;
    std::uint16_t item = 0;
    std::uint16_t ticks = 0; ///< durée ; 0 : c'est fait, l'arme est pleine

    friend bool operator==(const WeaponReload&, const WeaponReload&) = default;
};

/// Ce qui arrive à un animal frappé.
enum class AnimalHitKind : std::uint8_t {
    Wound = 1, ///< blessé
    Kill = 2,  ///< tué
    Carve = 3, ///< mort, on le dépèce
};

/// Serveur → client : un joueur vient de toucher cet animal (éclats, son, geste).
struct AnimalHit {
    std::uint16_t animal = 0; ///< numéro d'entité (GameMessages.hpp, kFirstAnimalEntity)
    std::uint8_t player = 0;
    AnimalHitKind kind = AnimalHitKind::Wound;
    std::uint16_t damage = 0;

    friend bool operator==(const AnimalHit&, const AnimalHit&) = default;
};

/// Le temps qu'il fait. Valeurs figées (sauvegardées).
enum class Weather : std::uint8_t {
    Clear = 0,
    Cloudy = 1,
    Rain = 2,  ///< de la neige là où il gèle
    Storm = 3, ///< orage ; blizzard là où il gèle
    Fog = 4,
};
inline constexpr std::uint8_t kWeatherCount = 5;

/// Serveur → client : l'heure du monde (sim/DayClock.hpp) et la météo. Envoyé à l'arrivée, à chaque
/// changement, et de temps en temps pour que tous restent à la même heure.
struct WorldSky {
    std::uint16_t tick = 0; ///< depuis minuit
    std::uint16_t day = 1;
    Weather weather = Weather::Clear;
    bool leap = false; ///< on vient de dormir : l'heure a sauté

    friend bool operator==(const WorldSky&, const WorldSky&) = default;
};

/// De quoi parle une page du carnet de survie. Valeurs figées (sauvegardées).
enum class NoteKind : std::uint8_t {
    Harvested = 1, ///< rang dans data/resources.txt
    Crafted = 2,   ///< rang dans data/recipes.txt
    Consumed = 3,  ///< rang dans data/items.txt
    Hunted = 4,    ///< rang dans data/creatures.txt
};

/// Serveur → client : une première fois du joueur (docs/BRACELET.md § 5). `fresh` : à l'instant ;
/// sinon, une page déjà écrite, renvoyée à la connexion.
struct SurvivalNote {
    NoteKind kind = NoteKind::Harvested;
    std::uint16_t subject = 0;
    bool fresh = false;

    friend bool operator==(const SurvivalNote&, const SurvivalNote&) = default;
};

/// Serveur → client : l'arène d'un boss se ferme ou se rouvre (docs/BOSS.md). Fermée, on y entre mais on n'en
/// sort pas : la prédiction du client bute sur le même bord que le serveur (sim::Enclosure). 1/256 m.
struct ArenaState {
    std::uint8_t species = 0; ///< à qui elle est (kBossSpeciesShift) : ronces, barrières, éboulement…
    bool closed = false;
    std::array<std::int32_t, 3> center{}; ///< z : le bas
    std::uint16_t yaw = 0;
    std::uint16_t halfLength = 0; ///< rayon si `halfWidth` est nul
    std::uint16_t halfWidth = 0;
    std::uint16_t height = 0;

    friend bool operator==(const ArenaState&, const ArenaState&) = default;
};
inline constexpr std::uint8_t kMaxBossSpecies = 7; ///< trois bits

/// QuestState::news quand rien de neuf (arrivée d'un joueur).
inline constexpr std::uint8_t kNoMilestone = 0xFF;

/// Serveur → client : les étapes franchies de la trame (quest::Milestones), à l'arrivée puis à chaque progrès.
struct QuestState {
    std::uint16_t done = 0;
    std::uint8_t news = kNoMilestone; ///< l'étape qui vient d'être franchie
    std::uint8_t player = 0;          ///< par qui

    friend bool operator==(const QuestState&, const QuestState&) = default;
};

/// Serveur → client : l'artefact d'un boss est au sol, ou vient d'être ramassé.
struct RelicState {
    std::uint8_t mechanism = 0; ///< rang (quest::mechanisms)
    bool lying = false;
    std::array<std::int32_t, 3> position{};

    friend bool operator==(const RelicState&, const RelicState&) = default;
};

/// Client → serveur : ramasser un artefact, actionner un mécanisme à portée.
struct UseMechanism {
    std::uint8_t mechanism = 0;

    friend bool operator==(const UseMechanism&, const UseMechanism&) = default;
};

/// Serveur → passagers : le wagon part ; ils seront à l'autre bout dans quest::kRideTicks.
struct RideStarted {
    std::uint8_t mechanism = 0;

    friend bool operator==(const RideStarted&, const RideStarted&) = default;
};

/// Client → serveur : le code tapé sur le pavé d'un bunker à portée. S'il est bon, un QuestState l'annonce à tous.
struct EnterCode {
    std::uint8_t mechanism = 0;
    std::uint16_t code = 0; ///< 0 à quest::kMaxCode

    friend bool operator==(const EnterCode&, const EnterCode&) = default;
};

/// Serveur → celui qui l'a tapé : mauvais code.
struct CodeRefused {
    std::uint8_t mechanism = 0;

    friend bool operator==(const CodeRefused&, const CodeRefused&) = default;
};

enum class GameEventType : std::uint8_t {
    InventoryContents = 1,
    MoveItem = 2,
    CraftRequest = 3,
    CraftStatus = 4,
    PlayerDied = 5,
    ChooseSurvivor = 6,
    SurvivorStatus = 7,
    JournalEntry = 8,
    ClueLocked = 9,
    MapChunks = 10,
    ResourceStruck = 11,
    PlayerLook = 12,
    BossStatus = 13,
    BossHit = 14,
    PlayerHurt = 15,
    WeaponFired = 16,
    UseStation = 17,
    MoveChestItem = 18,
    ChestContents = 19,
    StationNotice = 20,
    PlayerCrafting = 21,
    WeaponReload = 22,
    AnimalHit = 23,
    WorldSky = 24,
    SurvivalNote = 25,
    ArenaState = 26,
    QuestState = 27,
    RelicState = 28,
    UseMechanism = 29,
    RideStarted = 30,
    EnterCode = 31,
    CodeRefused = 32,
};

using GameEvent = std::variant<InventoryContents, MoveItem, CraftRequest, CraftStatus, PlayerDied,
                               ChooseSurvivor, SurvivorStatus, JournalEntry, ClueLocked, MapChunks,
                               ResourceStruck, PlayerLook, BossStatus, BossHit, PlayerHurt,
                               WeaponFired, UseStation, MoveChestItem, ChestContents,
                               StationNotice, PlayerCrafting, WeaponReload, AnimalHit, WorldSky,
                               SurvivalNote, ArenaState, QuestState, RelicState,
                               UseMechanism, RideStarted, EnterCode, CodeRefused>;

[[nodiscard]] std::vector<std::byte> encodeGameEvent(const GameEvent& message);

/// Relit un message fiable. std::nullopt s'il est invalide (type inconnu, case hors limites,
/// quantité nulle avec un objet, octets en trop…).
[[nodiscard]] std::optional<GameEvent> decodeGameEvent(std::span<const std::byte> bytes);

} // namespace odyssee::net
