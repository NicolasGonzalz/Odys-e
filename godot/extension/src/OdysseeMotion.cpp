#include "OdysseeMotion.hpp"

#include "Units.hpp"

#include "odyssee/client/SnapshotObstacles.hpp"
#include "odyssee/core/Config.hpp"
#include "odyssee/data/StationPlacement.hpp"
#include "odyssee/net/Quantize.hpp"
#include "odyssee/quest/Barriers.hpp"
#include "odyssee/sim/Water.hpp"
#include "odyssee/world/WorldTerrain.hpp"

#include <godot_cpp/core/class_db.hpp>

#include <algorithm>
#include <cstdlib>

namespace odyssee::godot {

using ::godot::ClassDB;
using ::godot::D_METHOD;
using ::godot::Vector3;

namespace {

constexpr double kTickSeconds = 1.0 / static_cast<double>(kTickRate);
constexpr int kMaxStepsPerFrame = 5; ///< après un gel, on ne rattrape pas indéfiniment

/// Plus loin que ce qu'on parcourt en un pas, quoi qu'on fasse.
bool isLeap(const std::array<std::int32_t, 3>& from, const std::array<std::int32_t, 3>& to) {
    constexpr std::int32_t kLeap = 8 * 256;
    return std::abs(from[0] - to[0]) > kLeap || std::abs(from[1] - to[1]) > kLeap || std::abs(from[2] - to[2]) > kLeap;
}

float axis(double value) {
    return static_cast<float>(std::clamp(value, -1.0, 1.0));
}

} // namespace

void OdysseeMotion::setup(const ::godot::Ref<OdysseeWorld>& world,
                          const ::godot::Ref<OdysseeConnection>& connection,
                          const ::godot::Ref<OdysseeCatalog>& catalog) {
    _world = world;
    _connection = connection;
    _catalog = catalog;
    _prediction.reset();
    _movement.reset();
}

void OdysseeMotion::set_input(const ::godot::Vector2& move, double heading, double pitch,
                              int buttons, int heldSlot) {
    _input.moveForward = net::quantizeAxis(axis(static_cast<double>(move.y)));
    _input.moveRight = net::quantizeAxis(axis(static_cast<double>(move.x)));
    _input.yaw = units::headingFromGodot(heading);
    _input.pitch = units::pitchFromGodot(pitch);
    _input.buttons = static_cast<std::uint16_t>(buttons & net::kKnownInputButtons);
    _input.heldSlot =
        static_cast<std::uint8_t>(std::clamp(heldSlot, 0, static_cast<int>(kHotbarSlots) - 1));
}

void OdysseeMotion::update(double delta) {
    if (_world.is_null()) {
        return;
    }
    _accumulated += delta;
    for (int count = 0; count < kMaxStepsPerFrame && _accumulated >= kTickSeconds; ++count) {
        step();
        _accumulated -= kTickSeconds;
    }
    if (_accumulated >= kTickSeconds) {
        _accumulated = 0.0; // trop de retard : on repart du présent
    }
}

::godot::Dictionary OdysseeMotion::preview_station(const ::godot::String& itemKey) {
    ::godot::Dictionary shown;
    const auto kind = data::stationKindOf(itemKey.utf8().get_data());
    if (!kind || _world.is_null() || _connection.is_null() || !_connection->latest()) {
        return shown;
    }
    const auto others = client::snapshotStations(*_connection->latest());
    const data::StationSpot spot = data::stationSpotBefore(movementTerrain(), _state.position,
                                                           _input.yaw, *kind, others);
    shown["position"] = units::toGodot(spot.station.position);
    shown["heading"] = units::headingToGodot(spot.station.yaw);
    shown["fits"] = spot.fits;
    return shown;
}

bool OdysseeMotion::is_water_ahead() {
    return _world.is_valid() && sim::isWaterAhead(movementTerrain(), _state.position, _input.yaw);
}

void OdysseeMotion::teleport(const Vector3& feet) {
    _state.position = units::fromGodot(feet);
    _state.velocity = {0, 0, 0};
    _previousShown = _state.position;
    _currentShown = _state.position;
    _accumulated = 0.0;
}

void OdysseeMotion::step() {
    _previousShown = _currentShown;
    if (_connection.is_valid() && _connection->connected()) {
        stepOnline();
        return;
    }
    _prediction.reset();
    stepOffline();
}

void OdysseeMotion::stepOffline() {
    _state = sim::step(_state, _input, movementTerrain());
    _currentShown = _state.position;
}

void OdysseeMotion::stepOnline() {
    const sim::Terrain& terrain = movementTerrain();
    if (!_prediction || _predictionSession != _connection->sessionId()) {
        _prediction = std::make_unique<client::Prediction>(terrain); // nouvelle partie
        _predictionSession = _connection->sessionId();
        _seenSnapshot = 0;
    }
    followServer();
    if (!_prediction->started()) {
        return; // on attend le premier snapshot : le serveur dit où on apparaît
    }
    if (_prediction->advance(_input)) {
        _connection->sendInputs(_prediction->history().recentBatch());
    }
    _state = *_prediction->state();
    _currentShown = _prediction->displayPosition(); // les corrections fondent en quelques pas
    if (isLeap(_previousShown, _currentShown)) {
        _previousShown = _currentShown; // déposé ailleurs (wagon, réveil) : on ne traverse pas la carte
    }
}

void OdysseeMotion::followServer() {
    const auto self = _connection->playerId();
    const auto& snapshot = _connection->latest();
    if (!self || !snapshot || _connection->snapshotVersion() == _seenSnapshot) {
        return;
    }
    _seenSnapshot = _connection->snapshotVersion();
    updateObstacles(*snapshot);
    if (_prediction->started()) {
        _prediction->reconcile(*snapshot, *self); // recalage sur la vérité du serveur
        return;
    }
    startPrediction(*snapshot, *self);
}

void OdysseeMotion::startPrediction(const net::Snapshot& snapshot, net::PlayerId self) {
    if (!_prediction->start(snapshot, self)) {
        return;
    }
    _state = *_prediction->state();
    _previousShown = _state.position;
    _currentShown = _state.position;
    emit_signal("spawned", units::headingToGodot(_state.yaw)); // la caméra prend ce cap
}

const sim::Terrain& OdysseeMotion::movementTerrain() {
    const sim::Terrain& base = _world->terrain();
    if (!_movement || _movementBase != &base) { // la carte a été (re)chargée
        _prediction.reset();
        _movement =
            std::make_unique<sim::ObstacleTerrain>(base, world::WorldTerrain::kPlayerRadius);
        _movementBase = &base;
        _barriersFor.reset();
    }
    return *_movement;
}

void OdysseeMotion::updateObstacles(const net::Snapshot& snapshot) {
    const data::ResourceCatalog* types = _catalog.is_valid() ? _catalog->resources() : nullptr;
    if (types != nullptr) {
        _movement->setObstacles(client::snapshotObstacles(snapshot, *types));
    }
    _movement->setEnclosures(_connection->enclosures());
    updateBarriers();
}

void OdysseeMotion::updateBarriers() {
    const quest::Milestones done = _connection->milestones();
    if (_barriersFor != done) {
        _movement->setBarriers(quest::closedBarriers(_world->markers(), done));
        _barriersFor = done;
    }
}

Vector3 OdysseeMotion::get_feet_position() const {
    const auto alpha = static_cast<float>(_accumulated / kTickSeconds);
    return units::toGodot(_previousShown).lerp(units::toGodot(_currentShown), alpha);
}

Vector3 OdysseeMotion::get_velocity() const {
    // 1/256 m par tick → m/s.
    const auto scale = static_cast<float>(kTickRate) / net::kPositionUnitsPerMeter;
    const auto& v = _state.velocity;
    return Vector3(static_cast<float>(v[0]), static_cast<float>(v[2]), static_cast<float>(v[1])) *
           scale;
}

float OdysseeMotion::get_stamina() const {
    return static_cast<float>(_state.stamina) / static_cast<float>(sim::kDefaultTuning.maxStamina);
}

int OdysseeMotion::get_corrections() const {
    return _prediction ? static_cast<int>(_prediction->corrections()) : 0;
}

void OdysseeMotion::_bind_methods() {
    ClassDB::bind_method(D_METHOD("setup", "world", "connection", "catalog"),
                         &OdysseeMotion::setup);
    ClassDB::bind_method(D_METHOD("set_input", "move", "heading", "pitch", "buttons", "held_slot"),
                         &OdysseeMotion::set_input);
    ClassDB::bind_method(D_METHOD("update", "delta"), &OdysseeMotion::update);
    ClassDB::bind_method(D_METHOD("preview_station", "item_key"), &OdysseeMotion::preview_station);
    ClassDB::bind_method(D_METHOD("is_water_ahead"), &OdysseeMotion::is_water_ahead);
    ClassDB::bind_method(D_METHOD("teleport", "feet"), &OdysseeMotion::teleport);
    ClassDB::bind_method(D_METHOD("get_feet_position"), &OdysseeMotion::get_feet_position);
    ClassDB::bind_method(D_METHOD("get_velocity"), &OdysseeMotion::get_velocity);
    ClassDB::bind_method(D_METHOD("is_grounded"), &OdysseeMotion::is_grounded);
    ClassDB::bind_method(D_METHOD("is_crouched"), &OdysseeMotion::is_crouched);
    ClassDB::bind_method(D_METHOD("is_sprinting"), &OdysseeMotion::is_sprinting);
    ClassDB::bind_method(D_METHOD("is_exhausted"), &OdysseeMotion::is_exhausted);
    ClassDB::bind_method(D_METHOD("get_stamina"), &OdysseeMotion::get_stamina);
    ClassDB::bind_method(D_METHOD("get_corrections"), &OdysseeMotion::get_corrections);

    BIND_ENUM_CONSTANT(BUTTON_JUMP);
    BIND_ENUM_CONSTANT(BUTTON_SPRINT);
    BIND_ENUM_CONSTANT(BUTTON_CROUCH);
    BIND_ENUM_CONSTANT(BUTTON_USE);
    BIND_ENUM_CONSTANT(BUTTON_PRIMARY);
    BIND_ENUM_CONSTANT(BUTTON_SECONDARY);
    BIND_ENUM_CONSTANT(BUTTON_RELOAD);
    BIND_ENUM_CONSTANT(BUTTON_MASK);

    ADD_SIGNAL(
        ::godot::MethodInfo("spawned", ::godot::PropertyInfo(::godot::Variant::FLOAT, "heading")));
}

} // namespace odyssee::godot
