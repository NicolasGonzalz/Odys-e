// Le lien avec le serveur de jeu côté Godot : poignée de main, snapshots, autres joueurs
// interpolés, entités fixes (ressources, sacs, indices, postes).
#pragma once

#include "OdysseeWorld.hpp"

#include "odyssee/net/GameEvents.hpp"
#include "odyssee/quest/Milestone.hpp"
#include "odyssee/sim/Enclosure.hpp"
#include "odyssee/client/Interpolation.hpp"
#include "odyssee/client/ServerLink.hpp"
#include "odyssee/net/GameEvents.hpp"
#include "odyssee/net/GameMessages.hpp"

#include <godot_cpp/classes/ref.hpp>
#include <godot_cpp/classes/ref_counted.hpp>
#include <godot_cpp/variant/array.hpp>
#include <godot_cpp/variant/dictionary.hpp>
#include <godot_cpp/variant/string.hpp>

#include <cstdint>
#include <map>
#include <optional>
#include <vector>

namespace odyssee::godot {

/// À appeler à chaque image : poll(delta). Les événements fiables (inventaire, fabrication…)
/// sont mis de côté pour les classes qui les lisent (take_events côté C++).
class OdysseeConnection : public ::godot::RefCounted {
    GDCLASS(OdysseeConnection, ::godot::RefCounted)

  public:
    enum State { OFFLINE, CONNECTING, CONNECTED, FAILED };
    /// La table de l'abri, posée au démarrage du monde : toujours le premier poste.
    enum FixedEntity { SHELTER_TABLE = net::kFirstStationEntity };

    /// La carte chargée ici : refus si le serveur en annonce une autre.
    void set_world(const ::godot::Ref<OdysseeWorld>& world) { _world = world; }

    bool connect_to_server(const ::godot::String& address, const ::godot::String& playerName,
                           const ::godot::String& inviteCode);
    void disconnect_from_server();
    void poll(double delta);

    [[nodiscard]] int get_state() const { return _state; }
    [[nodiscard]] ::godot::String get_status() const { return _status; }
    [[nodiscard]] int get_ping_ms() const;
    [[nodiscard]] float get_loss_percent() const;
    [[nodiscard]] int get_player_id() const;
    /// {health, hunger, thirst}, de 0 à 1 (pleins hors ligne).
    [[nodiscard]] ::godot::Dictionary get_vitals() const;

    /// Change à chaque nouveau snapshot : les entités fixes ne se relisent que dans ce cas.
    [[nodiscard]] int get_snapshot_version() const { return static_cast<int>(_snapshotVersion); }
    /// Autres joueurs à l'instant affiché : {id, position, heading, flags}.
    [[nodiscard]] ::godot::Array get_remote_players() const;
    /// Boss à l'instant affiché : {id, position, heading, species, move}.
    [[nodiscard]] ::godot::Array get_bosses() const;
    /// Animaux à l'instant affiché : {id, position, heading, species, move}. `species` : rang dans
    /// get_creatures() ; `move` : nom du mouvement dans art/exports/faune/<animal>.json.
    [[nodiscard]] ::godot::Array get_animals() const;
    /// Entités fixes du dernier snapshot : {id, kind, position, heading, flags}, et pour un
    /// poste, `station` : la clé de son objet.
    [[nodiscard]] ::godot::Array get_fixed_entities() const;

    // --- C++ seulement ---------------------------------------------------------------------------
    [[nodiscard]] bool connected() const { return _state == CONNECTED; }
    [[nodiscard]] std::optional<net::PlayerId> playerId() const;
    [[nodiscard]] const std::optional<net::Snapshot>& latest() const { return _latest; }
    [[nodiscard]] std::uint64_t snapshotVersion() const { return _snapshotVersion; }
    /// Change à chaque connexion : la prédiction repart de zéro.
    [[nodiscard]] std::uint32_t sessionId() const { return _sessionId; }
    /// Les arènes de boss fermées en ce moment, par espèce : la prédiction bute sur leur bord comme le serveur.
    void setArena(const net::ArenaState& arena);
    [[nodiscard]] std::vector<sim::Enclosure> enclosures() const;
    /// Où en est la trame : ses murs encore debout arrêtent la prédiction comme le serveur.
    void setMilestones(quest::Milestones done) { _milestones = done; }
    [[nodiscard]] quest::Milestones milestones() const { return _milestones; }
    void sendInputs(const net::InputBatch& batch);
    bool sendEvent(const net::GameEvent& event);
    [[nodiscard]] std::vector<net::GameEvent> takeEvents();

  protected:
    static void _bind_methods();

  private:
    void keepSnapshots();
    void keepEvents();
    void updateState();
    [[nodiscard]] ::godot::String refusalText() const;
    void fail(const ::godot::String& why);
    void setState(State state, const ::godot::String& status);
    [[nodiscard]] bool hasServerMap() const;

    ::godot::Ref<OdysseeWorld> _world;
    std::optional<client::ServerLink> _link;
    std::optional<net::Snapshot> _latest;
    std::vector<net::GameEvent> _events;
    client::Interpolation _remote;
    std::uint64_t _snapshotVersion = 0;
    std::uint32_t _sessionId = 0;
    std::map<std::uint8_t, sim::Enclosure> _enclosures;
    quest::Milestones _milestones;
    State _state = OFFLINE;
    ::godot::String _status;
};

} // namespace odyssee::godot

VARIANT_ENUM_CAST(odyssee::godot::OdysseeConnection::State);
VARIANT_ENUM_CAST(odyssee::godot::OdysseeConnection::FixedEntity);
