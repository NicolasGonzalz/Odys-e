#include "WorldLoading.hpp"

#include "odyssee/core/Log.hpp"
#include "odyssee/world/WorldFileLoader.hpp"
#include "odyssee/world/WorldTerrain.hpp"

#include <algorithm>
#include <iterator>
#include <memory>
#include <utility>
#include <vector>

namespace odyssee::server {

namespace {

constexpr log::Logger kLog{"server"};

std::vector<world::Marker> markersOf(const world::WorldFile& world, world::MarkerKind kind) {
    std::vector<world::Marker> found;
    std::ranges::copy_if(world.markers, std::back_inserter(found),
                         [kind](const world::Marker& marker) { return marker.kind == kind; });
    return found;
}

/// Ce près de quoi un indice peut être posé : tout, sauf les murs et les troupeaux (plusieurs du même nom).
std::vector<world::Marker> anchorsOf(const world::WorldFile& world) {
    std::vector<world::Marker> anchors = world.markers;
    std::erase_if(anchors, [](const world::Marker& marker) {
        return marker.kind == world::MarkerKind::Barrier || marker.kind == world::MarkerKind::Herd;
    });
    return anchors;
}

} // namespace

std::optional<GameWorld> loadGameWorld(const std::string& path) {
    auto decoded = world::loadWorldFile(path);
    if (!decoded.world) {
        kLog.error("carte « {} » non chargée : {}", path, world::describe(decoded.error));
        return std::nullopt;
    }
    const auto marker = world::findPlayerSpawn(*decoded.world);
    if (!marker) {
        kLog.error("carte « {} » sans point d'apparition des joueurs", path);
        return std::nullopt;
    }

    const std::uint64_t fingerprint = decoded.world->fingerprint;
    auto loot = markersOf(*decoded.world, world::MarkerKind::Loot);
    const auto bosses = markersOf(*decoded.world, world::MarkerKind::Boss);
    auto herds = markersOf(*decoded.world, world::MarkerKind::Herd);
    const auto mechanisms = markersOf(*decoded.world, world::MarkerKind::Mechanism);
    auto barriers = markersOf(*decoded.world, world::MarkerKind::Barrier);
    auto places = anchorsOf(*decoded.world);
    auto climate = std::move(decoded.world->climate);
    auto terrain = std::make_unique<world::WorldTerrain>(std::move(*decoded.world));
    kLog.info(
        "carte « {} » chargée : {} volumes de collision, {} points de loot, apparition « {} »",
        path, terrain->world().boxes.size(), loot.size(), marker->id);
    GameWorld world(std::move(terrain), SpawnPoint{marker->position, marker->yaw}, fingerprint);
    world.setLootMarkers(std::move(loot));
    world.addBosses(bosses);
    world.setPlaces(std::move(places));
    world.setMechanisms(mechanisms);
    world.setBarriers(std::move(barriers));
    world.setClimate(std::move(climate));
    world.setTerritories(std::move(herds));
    return world;
}

} // namespace odyssee::server
