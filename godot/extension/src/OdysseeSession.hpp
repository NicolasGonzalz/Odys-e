// Ce que le serveur dit du joueur local, par événements fiables : inventaire, fabrication,
// survivant, mort, journal, carte. Et les demandes qu'il peut lui faire. Pour l'interface.
#pragma once

#include "ExploredMap.hpp"
#include "Journal.hpp"
#include "OdysseeCatalog.hpp"
#include "OdysseeConnection.hpp"
#include "QuestView.hpp"

#include "odyssee/net/GameEvents.hpp"

#include <godot_cpp/classes/ref.hpp>
#include <godot_cpp/classes/ref_counted.hpp>
#include <godot_cpp/variant/array.hpp>
#include <godot_cpp/variant/packed_string_array.hpp>
#include <godot_cpp/variant/string.hpp>

#include <array>
#include <cstdint>
#include <optional>
#include <vector>
#include <span>

namespace odyssee::godot {

/// À appeler après OdysseeConnection.poll : poll() lit les événements reçus et émet les signaux.
class OdysseeSession : public ::godot::RefCounted {
    GDCLASS(OdysseeSession, ::godot::RefCounted)

  public:
    // Mêmes valeurs que net::CraftOutcome.
    enum CraftOutcome {
        CRAFT_STARTED = 1,
        CRAFT_DONE = 2,
        CRAFT_BUSY = 3,
        CRAFT_NEED_STATION = 4,
        CRAFT_MISSING_INGREDIENTS = 5,
        CRAFT_UNKNOWN_RECIPE = 6,
    };

    // Mêmes valeurs que net::StationOutcome.
    enum StationOutcome {
        STATION_PLACED = 1,
        STATION_PICKED_UP = 2,
        STATION_NO_SPOT = 3,
        STATION_TOO_MANY = 4,
        STATION_NOT_EMPTY = 5,
        STATION_BAG_FULL = 6,
        STATION_REST_SET = 7,
        STATION_WAITING = 8,
        STATION_SLEPT = 9,
    };

    // Mêmes valeurs que net::Weather.
    enum Weather {
        WEATHER_CLEAR = 0,
        WEATHER_CLOUDY = 1,
        WEATHER_RAIN = 2,
        WEATHER_STORM = 3,
        WEATHER_FOG = 4,
    };

    // Mêmes valeurs que net::NoteKind.
    enum NoteKind {
        NOTE_HARVESTED = 1,
        NOTE_CRAFTED = 2,
        NOTE_CONSUMED = 3,
        NOTE_HUNTED = 4,
    };

    void setup(const ::godot::Ref<OdysseeConnection>& connection,
               const ::godot::Ref<OdysseeCatalog>& catalog);
    void poll();

    /// 25 cases (les 5 premières : barre d'outils) : {key, name, icon, category, count} ; vide
    /// avant la première réception.
    [[nodiscard]] ::godot::Array get_inventory() const;
    void request_move_item(int from, int to);
    void request_craft(const ::godot::String& recipeKey);

    /// Se servir d'un poste à portée (numéro d'entité) : ouvrir un coffre, dormir. 0 : fermer le coffre.
    void request_use_station(int entity);
    /// Le contenu du coffre ouvert, comme get_inventory ; vide si aucun ne l'est.
    [[nodiscard]] ::godot::Array get_chest() const;
    /// Cases à la suite : l'inventaire, puis le coffre.
    void request_move_chest_item(int from, int to);

    /// Les survivants de data/story.txt, avec `taken` : déjà incarné par un autre joueur.
    [[nodiscard]] ::godot::Array get_survivors() const;
    /// Rang du survivant incarné, -1 tant qu'il n'est pas choisi ou connu.
    [[nodiscard]] int get_my_survivor() const;
    [[nodiscard]] bool knows_survivors() const { return _survivors.has_value(); }
    void request_choose_survivor(int index);

    /// Indices lus : {clue (voir OdysseeCatalog.get_clue), generic, finder}.
    [[nodiscard]] ::godot::Array get_journal() const;
    [[nodiscard]] ::godot::Array get_understood_steps() const;
    [[nodiscard]] ::godot::PackedStringArray get_memories() const;

    /// Le carnet de survie, dans l'ordre où il s'écrit : {kind (NoteKind), subject (rang au catalogue)}.
    [[nodiscard]] ::godot::Array get_notes() const;
    /// La dernière annonce du ciel : {hour (0 à 24), day, weather}. Vide avant la première.
    [[nodiscard]] ::godot::Dictionary get_sky() const;
    /// Heures du monde qui passent en une seconde.
    [[nodiscard]] static float get_hours_per_second();

    /// La trame principale (voir QuestView) : étapes franchies par le groupe, ce qui la fait avancer.
    [[nodiscard]] ::godot::PackedStringArray get_milestones() const { return _quest.milestones(); }
    [[nodiscard]] ::godot::Array get_mechanisms() const { return _quest.mechanisms(); }
    /// Ramasser un morceau de clé, actionner un mécanisme à portée (`rank` de get_mechanisms).
    void request_use_mechanism(int rank);
    /// Tape un code (0 à 9999) sur le pavé d'un bunker ; `code_refused` s'il est mauvais.
    void request_enter_code(int rank, int code);

    /// Un autre joueur : {name, survivor (rang, -1), item (clé, vide), item_model}. Vide si inconnu.
    [[nodiscard]] ::godot::Dictionary get_player_look(int player) const;

    /// Carrés de carte (Vector2i, kMapChunkMeters de côté) : la carte commune, ou ses souvenirs.
    [[nodiscard]] ::godot::Array get_map_chunks(bool shared) const;
    [[nodiscard]] static int get_map_chunk_meters();

    // --- Traitement des événements (std::visit) -------------------------------------------------
    void operator()(const net::InventoryContents& contents);
    void operator()(const net::CraftStatus& status);
    void operator()(const net::PlayerDied& died);
    void operator()(const net::SurvivorStatus& status);
    void operator()(const net::JournalEntry& entry);
    void operator()(const net::ClueLocked& locked);
    void operator()(const net::MapChunks& chunks);
    void operator()(const net::ResourceStruck& struck);
    void operator()(const net::PlayerLook& look);
    void operator()(const net::BossStatus& status);
    void operator()(const net::BossHit& hit);
    void operator()(const net::AnimalHit& hit);
    void operator()(const net::PlayerHurt& hurt);
    void operator()(const net::WeaponFired& fired);
    void operator()(const net::ChestContents& contents);
    void operator()(const net::StationNotice& notice);
    void operator()(const net::PlayerCrafting& craft);
    void operator()(const net::WeaponReload& reload);
    void operator()(const net::WorldSky& sky);
    void operator()(const net::SurvivalNote& note);
    void operator()(const net::ArenaState& arena);
    void operator()(const net::QuestState& state);
    void operator()(const net::RelicState& relic);
    void operator()(const net::RideStarted& ride);
    void operator()(const net::CodeRefused& refusal);
    template <typename ClientRequest> void operator()(const ClientRequest& /*sent, not received*/) {}

  protected:
    static void _bind_methods();

  private:
    void forgetSession();
    [[nodiscard]] ::godot::Array describeSlots(std::span<const net::InventorySlot> slots) const;
    [[nodiscard]] ::godot::String recipeKey(std::uint16_t recipe) const;

    ::godot::Ref<OdysseeConnection> _connection;
    ::godot::Ref<OdysseeCatalog> _catalog;
    std::uint32_t _session = 0;
    std::optional<net::InventoryContents> _inventory;
    net::ChestContents _chest; ///< aucune case : pas de coffre ouvert
    std::optional<net::SurvivorStatus> _survivors;
    std::array<std::optional<net::PlayerLook>, kMaxPlayers> _looks;
    Journal _journal;
    std::vector<net::SurvivalNote> _notes;
    std::optional<net::WorldSky> _sky;
    ExploredMap _map;
    QuestView _quest;
    bool _greeting = false; ///< premier lot après la connexion : le journal déjà écrit
};

} // namespace odyssee::godot

VARIANT_ENUM_CAST(odyssee::godot::OdysseeSession::CraftOutcome);
VARIANT_ENUM_CAST(odyssee::godot::OdysseeSession::StationOutcome);
VARIANT_ENUM_CAST(odyssee::godot::OdysseeSession::Weather);
VARIANT_ENUM_CAST(odyssee::godot::OdysseeSession::NoteKind);
