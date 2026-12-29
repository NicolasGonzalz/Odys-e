#include "OdysseeConnection.hpp"

#include "ServerAddress.hpp"
#include "TextConvert.hpp"
#include "Units.hpp"

#include "odyssee/core/Config.hpp"
#include "odyssee/data/StationKind.hpp"
#include "odyssee/net/AnimalMove.hpp"
#include "odyssee/net/ControlMessages.hpp"
#include "odyssee/sim/Movement.hpp"

#include "odyssee/sim/Replication.hpp"

#include <godot_cpp/core/class_db.hpp>
#include <godot_cpp/variant/utility_functions.hpp>

#include <chrono>
#include <string>
#include <utility>

namespace odyssee::godot {

using ::godot::Array;
using ::godot::ClassDB;
using ::godot::D_METHOD;
using ::godot::Dictionary;
using ::godot::String;

namespace {

using Clock = std::chrono::steady_clock;

std::string utf8(const String& text) {
    return text.strip_edges().utf8().get_data();
}

float vitalFraction(std::uint8_t percent) {
    return static_cast<float>(percent) / static_cast<float>(net::kMaxVital);
}

Dictionary describeEntity(const net::EntityState& entity) {
    Dictionary shown;
    shown["id"] = static_cast<int>(entity.id);
    shown["kind"] = static_cast<int>(entity.kind);
    shown["position"] = units::toGodot(entity.position);
    shown["heading"] = units::headingToGodot(entity.yaw);
    shown["flags"] = static_cast<int>(entity.flags);
    const auto station = entity.kind == net::EntityKind::Station ? data::stationKindFrom(entity.flags) : std::nullopt;
    if (station) { // la clé de son objet (data/items.txt) : modèle, nom
        shown["station"] = String(std::string(data::stationItemKey(*station)).c_str());
    }
    return shown;
}

} // namespace

bool OdysseeConnection::connect_to_server(const String& address, const String& playerName,
                                          const String& inviteCode) {
    disconnect_from_server();
    const auto server = parseServerAddress(utf8(address));
    if (!server) {
        setState(FAILED, String::utf8("Adresse invalide (exemple : 89.92.152.61:58121)"));
        return false;
    }
    _link = client::ServerLink::open(utf8(playerName), *server, utf8(inviteCode));
    if (!_link) {
        setState(FAILED, String::utf8("Impossible d'ouvrir un socket UDP"));
        return false;
    }
    ++_sessionId; // la prédiction repart de zéro
    ++_snapshotVersion;
    _remote = client::Interpolation{};
    _link->connect(Clock::now());
    setState(CONNECTING, String::utf8("Connexion…"));
    return true;
}

void OdysseeConnection::disconnect_from_server() {
    if (_link) {
        _link->disconnect();
        _link->poll(Clock::now()); // prévient le serveur : la place se libère tout de suite
        _link.reset();
    }
    _latest.reset();
    _enclosures.clear();
    _milestones = {};
    _events.clear();
    ++_snapshotVersion; // les entités fixes affichées disparaissent
    if (_state == CONNECTING || _state == CONNECTED) {
        setState(OFFLINE, String::utf8("Hors ligne"));
    }
}

void OdysseeConnection::poll(double delta) {
    if (!_link) {
        return;
    }
    _link->poll(Clock::now());
    keepSnapshots();
    keepEvents();
    updateState();
    if (_link) { // une connexion perdue vient peut-être d'être fermée
        _remote.advance(delta * kTickRate);
    }
}

void OdysseeConnection::keepSnapshots() {
    for (auto& snapshot : _link->takeSnapshots()) {
        _remote.push(snapshot); // tous, même en retard : ils servent à interpoler
        if (!_latest || snapshot.serverTick > _latest->serverTick) {
            _latest = std::move(snapshot);
            ++_snapshotVersion;
        }
    }
}

void OdysseeConnection::keepEvents() {
    for (auto& event : _link->takeEvents()) {
        _events.push_back(std::move(event));
    }
}

void OdysseeConnection::updateState() {
    using net::ConnectionState;
    switch (_link->state()) {
    case ConnectionState::Connected:
        if (_state == CONNECTED) {
            return;
        }
        if (!hasServerMap()) {
            fail(String::utf8("Carte différente de celle du serveur : mettez le jeu à jour"));
            return;
        }
        setState(CONNECTED, String::utf8("Connecté"));
        return;
    case ConnectionState::Refused:
        fail(refusalText());
        return;
    case ConnectionState::TimedOut:
        fail(String::utf8("Le serveur ne répond pas (adresse, port ou code ?)"));
        return;
    case ConnectionState::Closed:
        fail(String::utf8("Déconnecté par le serveur"));
        return;
    case ConnectionState::Idle:
    case ConnectionState::Requesting:
    case ConnectionState::Answering:
        return;
    }
}

String OdysseeConnection::refusalText() const {
    const auto reason = _link->refuseReason();
    const std::string why = reason ? std::string(net::describe(*reason)) : "raison inconnue";
    return String::utf8((std::string("Connexion refusée : ") + why).c_str());
}

void OdysseeConnection::fail(const String& why) {
    disconnect_from_server();
    setState(FAILED, why);
}

void OdysseeConnection::setState(State state, const String& status) {
    _state = state;
    _status = status;
    if (state == FAILED) {
        ::godot::UtilityFunctions::push_warning(status);
    }
    emit_signal("connection_changed", static_cast<int>(state), status);
}

bool OdysseeConnection::hasServerMap() const {
    const auto serverMap = _link->serverWorldFingerprint();
    const std::uint64_t ownMap = _world.is_valid() ? _world->fingerprint() : 0;
    return serverMap && *serverMap == ownMap;
}

int OdysseeConnection::get_ping_ms() const {
    if (!_link || !_link->session() || !_link->session()->roundTripTime()) {
        return -1;
    }
    const auto roundTrip = *_link->session()->roundTripTime();
    return static_cast<int>(std::chrono::duration_cast<std::chrono::milliseconds>(roundTrip).count());
}

float OdysseeConnection::get_loss_percent() const {
    return _link ? static_cast<float>(_link->traffic(Clock::now()).incomingLossPercent) : 0.0f;
}

std::optional<net::PlayerId> OdysseeConnection::playerId() const {
    return _link ? _link->playerId() : std::nullopt;
}

int OdysseeConnection::get_player_id() const {
    const auto id = playerId();
    return id ? static_cast<int>(*id) : -1;
}

Dictionary OdysseeConnection::get_vitals() const {
    const net::OwnVitals vitals = _latest ? _latest->vitals : net::OwnVitals{};
    Dictionary shown;
    shown["health"] = vitalFraction(vitals.health);
    shown["hunger"] = vitalFraction(vitals.hunger);
    shown["thirst"] = vitalFraction(vitals.thirst);
    shown["warmth"] = vitalFraction(vitals.warmth);
    shown["toxin"] = vitalFraction(vitals.toxin);
    shown["filter"] = vitalFraction(vitals.filter);
    shown["gas"] = vitalFraction(vitals.gas);
    shown["temperature"] = static_cast<int>(vitals.temperature);
    shown["masked"] = vitals.masked;
    shown["sheltered"] = vitals.sheltered;
    return shown;
}

Array OdysseeConnection::get_remote_players() const {
    Array players;
    if (!_link) {
        return players;
    }
    const auto self = playerId();
    const std::optional<net::EntityId> except = self ? std::optional<net::EntityId>(*self) : std::nullopt;
    for (const client::ShownEntity& entity : _remote.sample(except)) {
        if (entity.kind != net::EntityKind::Player) {
            continue;
        }
        Dictionary shown;
        shown["id"] = static_cast<int>(entity.id);
        shown["position"] = units::toGodot(entity.position);
        shown["heading"] = units::headingToGodot(entity.yawDegrees);
        shown["grounded"] = (entity.flags & sim::PlayerFlag::kGrounded) != 0;
        shown["crouched"] = (entity.flags & sim::PlayerFlag::kCrouched) != 0;
        players.push_back(shown);
    }
    return players;
}

void OdysseeConnection::setArena(const net::ArenaState& arena) {
    if (arena.closed) {
        _enclosures[arena.species] = sim::enclosureOf(arena);
    } else {
        _enclosures.erase(arena.species);
    }
}

std::vector<sim::Enclosure> OdysseeConnection::enclosures() const {
    std::vector<sim::Enclosure> closed;
    for (const auto& [species, enclosure] : _enclosures) {
        closed.push_back(enclosure);
    }
    return closed;
}

Array OdysseeConnection::get_bosses() const {
    Array bosses;
    if (!_link) {
        return bosses;
    }
    for (const client::ShownEntity& entity : _remote.sample()) {
        if (entity.kind != net::EntityKind::Boss) {
            continue;
        }
        Dictionary shown;
        shown["id"] = static_cast<int>(entity.id);
        shown["position"] = units::toGodot(entity.position);
        shown["heading"] = units::headingToGodot(entity.yawDegrees);
        shown["species"] = entity.flags >> net::kBossSpeciesShift;
        shown["move"] = entity.flags & net::kBossMoveMask;
        bosses.push_back(shown);
    }
    return bosses;
}

Array OdysseeConnection::get_animals() const {
    Array animals;
    if (!_link) {
        return animals;
    }
    for (const client::ShownEntity& entity : _remote.sample()) {
        if (entity.kind != net::EntityKind::Animal) {
            continue;
        }
        const auto move = static_cast<net::AnimalMove>(entity.flags & net::kAnimalMoveMask);
        Dictionary shown;
        shown["id"] = static_cast<int>(entity.id);
        shown["position"] = units::toGodot(entity.position);
        shown["heading"] = units::headingToGodot(entity.yawDegrees);
        shown["species"] = entity.flags >> net::kAnimalSpeciesShift;
        shown["move"] = toGodot(net::nameOf(move));
        animals.push_back(shown);
    }
    return animals;
}

Array OdysseeConnection::get_fixed_entities() const {
    Array entities;
    if (!_latest) {
        return entities;
    }
    for (const net::EntityState& entity : _latest->entities) {
        if (!net::isMoving(entity.kind)) {
            entities.push_back(describeEntity(entity));
        }
    }
    return entities;
}

void OdysseeConnection::sendInputs(const net::InputBatch& batch) {
    if (_link && _link->connected()) {
        _link->sendInputs(batch, Clock::now());
    }
}

bool OdysseeConnection::sendEvent(const net::GameEvent& event) {
    return _link && _link->sendEvent(event);
}

std::vector<net::GameEvent> OdysseeConnection::takeEvents() {
    return std::exchange(_events, {});
}

void OdysseeConnection::_bind_methods() {
    ClassDB::bind_method(D_METHOD("set_world", "world"), &OdysseeConnection::set_world);
    ClassDB::bind_method(D_METHOD("connect_to_server", "address", "player_name", "invite_code"),
                         &OdysseeConnection::connect_to_server);
    ClassDB::bind_method(D_METHOD("disconnect_from_server"), &OdysseeConnection::disconnect_from_server);
    ClassDB::bind_method(D_METHOD("poll", "delta"), &OdysseeConnection::poll);
    ClassDB::bind_method(D_METHOD("get_state"), &OdysseeConnection::get_state);
    ClassDB::bind_method(D_METHOD("get_status"), &OdysseeConnection::get_status);
    ClassDB::bind_method(D_METHOD("get_ping_ms"), &OdysseeConnection::get_ping_ms);
    ClassDB::bind_method(D_METHOD("get_loss_percent"), &OdysseeConnection::get_loss_percent);
    ClassDB::bind_method(D_METHOD("get_player_id"), &OdysseeConnection::get_player_id);
    ClassDB::bind_method(D_METHOD("get_vitals"), &OdysseeConnection::get_vitals);
    ClassDB::bind_method(D_METHOD("get_snapshot_version"), &OdysseeConnection::get_snapshot_version);
    ClassDB::bind_method(D_METHOD("get_remote_players"), &OdysseeConnection::get_remote_players);
    ClassDB::bind_method(D_METHOD("get_bosses"), &OdysseeConnection::get_bosses);
    ClassDB::bind_method(D_METHOD("get_animals"), &OdysseeConnection::get_animals);
    ClassDB::bind_method(D_METHOD("get_fixed_entities"), &OdysseeConnection::get_fixed_entities);

    BIND_ENUM_CONSTANT(OFFLINE);
    BIND_ENUM_CONSTANT(CONNECTING);
    BIND_ENUM_CONSTANT(CONNECTED);
    BIND_ENUM_CONSTANT(FAILED);
    BIND_ENUM_CONSTANT(SHELTER_TABLE);

    ADD_SIGNAL(::godot::MethodInfo("connection_changed",
                                   ::godot::PropertyInfo(::godot::Variant::INT, "state"),
                                   ::godot::PropertyInfo(::godot::Variant::STRING, "status")));
}

} // namespace odyssee::godot
