#include "OdysseeWorld.hpp"

#include "TerrainMesh.hpp"
#include "Units.hpp"

#include "odyssee/net/Quantize.hpp"
#include "odyssee/sim/ProvisionalGround.hpp"
#include "odyssee/world/WorldFileLoader.hpp"
#include "odyssee/world/WorldFingerprint.hpp"

#include <godot_cpp/core/class_db.hpp>
#include <godot_cpp/variant/dictionary.hpp>
#include <godot_cpp/variant/utility_functions.hpp>

#include <utility>

namespace odyssee::godot {

using ::godot::Array;
using ::godot::ClassDB;
using ::godot::D_METHOD;
using ::godot::Dictionary;
using ::godot::String;
using ::godot::Vector3;

namespace {

constexpr float kUnitsPerMeter = net::kPositionUnitsPerMeter;

float meters(std::int64_t units) {
    return static_cast<float>(units) / kUnitsPerMeter;
}

Dictionary describeBox(const world::CollisionBox& box) {
    Dictionary shown;
    shown["center"] = units::toGodot(box.center);
    shown["size"] = Vector3(meters(2 * std::int64_t{box.halfExtents[0]}),
                            meters(2 * std::int64_t{box.halfExtents[2]}),
                            meters(2 * std::int64_t{box.halfExtents[1]}));
    shown["rotation_y"] = units::rotationToGodot(box.yaw);
    shown["cylinder"] = box.shape == world::BoxShape::Cylinder;
    shown["decor"] = box.decor;
    return shown;
}

Dictionary describeMarker(const world::Marker& marker) {
    Dictionary shown;
    shown["kind"] = static_cast<int>(marker.kind);
    shown["id"] = String::utf8(marker.id.c_str());
    shown["position"] = units::toGodot(marker.position);
    shown["heading"] = units::headingToGodot(marker.yaw);
    return shown;
}

} // namespace

OdysseeWorld::OdysseeWorld() : _flat(sim::provisionalGroundHeight()) {}

bool OdysseeWorld::load(const String& path) {
    auto decoded = world::loadWorldFile(path.utf8().get_data());
    if (!decoded.world) {
        _error = String::utf8(world::describe(decoded.error));
        ::godot::UtilityFunctions::push_warning(String::utf8("Carte non chargée : ") + path + " (" +
                                                _error + ")");
        return false;
    }
    _map = std::make_unique<world::WorldTerrain>(std::move(*decoded.world));
    _error = String();
    return true;
}

::godot::Vector2 OdysseeWorld::get_size() const {
    if (!_map) {
        return {};
    }
    const auto& terrain = _map->world().terrain;
    return {meters(terrain.width()), meters(terrain.depth())};
}

::godot::Vector2i OdysseeWorld::get_chunk_count() const {
    if (!_map) {
        return {};
    }
    const auto& terrain = _map->world().terrain;
    return {static_cast<int>(terrain.chunksX), static_cast<int>(terrain.chunksY)};
}

float OdysseeWorld::get_chunk_meters() const {
    if (!_map) {
        return 0.0f;
    }
    const auto& terrain = _map->world().terrain;
    return meters(std::int64_t{terrain.chunkQuads} * terrain.quadSize);
}

::godot::Ref<::godot::ArrayMesh> OdysseeWorld::build_chunk_mesh(int chunkX, int chunkY,
                                                                int step) const {
    if (!_map || chunkX < 0 || chunkY < 0 || step < 1) {
        return {};
    }
    return buildTerrainChunk(_map->world(), static_cast<std::uint32_t>(chunkX),
                             static_cast<std::uint32_t>(chunkY), static_cast<std::uint32_t>(step));
}

float OdysseeWorld::ground_below(const Vector3& feet) const {
    const auto position = units::fromGodot(feet);
    return meters(terrain().groundBelow(position[0], position[1], position[2]));
}

float OdysseeWorld::ground_below_without_decor(const Vector3& feet) const {
    const auto position = units::fromGodot(feet);
    if (!_map) {
        return meters(terrain().groundBelow(position[0], position[1], position[2]));
    }
    return meters(_map->groundBelowWithoutDecor(position[0], position[1], position[2]));
}

bool OdysseeWorld::is_under_decor(const Vector3& point) const {
    if (!_map) {
        return false;
    }
    const auto position = units::fromGodot(point);
    return _map->isUnderDecor(position[0], position[1]);
}

Array OdysseeWorld::get_boxes() const {
    Array boxes;
    if (_map) {
        for (const world::CollisionBox& box : _map->world().boxes) {
            boxes.push_back(describeBox(box));
        }
    }
    return boxes;
}

Array OdysseeWorld::get_markers() const {
    Array markers;
    if (_map) {
        for (const world::Marker& marker : _map->world().markers) {
            markers.push_back(describeMarker(marker));
        }
    }
    return markers;
}

std::span<const world::Marker> OdysseeWorld::markers() const {
    return _map ? std::span<const world::Marker>(_map->world().markers) : std::span<const world::Marker>();
}

const sim::Terrain& OdysseeWorld::terrain() const {
    if (_map) {
        return *_map;
    }
    return _flat;
}

std::uint64_t OdysseeWorld::fingerprint() const {
    return _map ? _map->world().fingerprint : world::kNoMapFingerprint;
}

void OdysseeWorld::_bind_methods() {
    ClassDB::bind_method(D_METHOD("load", "path"), &OdysseeWorld::load);
    ClassDB::bind_method(D_METHOD("is_loaded"), &OdysseeWorld::is_loaded);
    ClassDB::bind_method(D_METHOD("get_error"), &OdysseeWorld::get_error);
    ClassDB::bind_method(D_METHOD("get_size"), &OdysseeWorld::get_size);
    ClassDB::bind_method(D_METHOD("get_chunk_count"), &OdysseeWorld::get_chunk_count);
    ClassDB::bind_method(D_METHOD("get_chunk_meters"), &OdysseeWorld::get_chunk_meters);
    ClassDB::bind_method(D_METHOD("build_chunk_mesh", "chunk_x", "chunk_y", "step"),
                         &OdysseeWorld::build_chunk_mesh);
    ClassDB::bind_method(D_METHOD("ground_below", "feet"), &OdysseeWorld::ground_below);
    ClassDB::bind_method(D_METHOD("ground_below_without_decor", "feet"),
                         &OdysseeWorld::ground_below_without_decor);
    ClassDB::bind_method(D_METHOD("is_under_decor", "point"), &OdysseeWorld::is_under_decor);
    ClassDB::bind_method(D_METHOD("get_boxes"), &OdysseeWorld::get_boxes);
    ClassDB::bind_method(D_METHOD("get_markers"), &OdysseeWorld::get_markers);
}

} // namespace odyssee::godot
