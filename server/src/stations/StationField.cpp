#include "stations/StationField.hpp"

#include "resources/HarvestReach.hpp"
#include "resources/ResourceComponents.hpp"

#include <algorithm>
#include <cstdlib>
#include <limits>

namespace odyssee::server {

static_assert(net::kFirstStationEntity + StationField::kMaxStations <= net::kFirstBossEntity,
              "les numéros des boss ne doivent pas chevaucher ceux des postes");
static_assert(data::kMaxChestSlots == net::kMaxChestEventSlots,
              "un coffre plein doit tenir dans un événement");

namespace {

bool within(const std::array<std::int32_t, 3>& feet, const std::array<std::int32_t, 3>& station) {
    const std::int64_t reach = StationField::kReach;
    return horizontalDistanceSquared(feet, station) <= reach * reach &&
           std::abs(std::int64_t{feet[2]} - station[2]) <= StationField::kReachHeight;
}

data::PlacedStation describe(const Station& station, const Placement& placement) {
    return {station.kind, placement.position, placement.yaw};
}

} // namespace

bool ChestSlots::empty() const {
    return std::ranges::all_of(slots,
                               [](const net::InventorySlot& slot) { return slot.count == 0; });
}

void StationField::placeShelterTable(ecs::Registry& registry, const sim::Terrain& terrain,
                                     const std::array<std::int32_t, 3>& spawn) {
    const std::int32_t x = spawn[0] + kShelterTableOffset[0] * 256;
    const std::int32_t y = spawn[1] + kShelterTableOffset[1] * 256;
    const std::int32_t below = terrain.groundBelow(x, y, spawn[2] + 512);
    const std::int32_t z = below != sim::kNoGround ? below : terrain.groundHeight(x, y);
    (void)place(registry, {data::StationKind::CartographyTable, {x, y, z}, 0}, true);
}

std::optional<ecs::Entity> StationField::place(ecs::Registry& registry,
                                               const data::PlacedStation& where, bool fixed) {
    const auto id = freeId(registry);
    if (!id) {
        return std::nullopt;
    }
    const ecs::Entity station = registry.create();
    registry.add<Station>(station, Station{where.kind, fixed});
    registry.add<Placement>(station, Placement{where.position, where.yaw});
    registry.add<NetworkEntity>(station, NetworkEntity{*id});
    if (const std::size_t slots = data::chestSlotsOf(where.kind); slots > 0) {
        registry.add<ChestSlots>(station, ChestSlots{std::vector<net::InventorySlot>(slots)});
    }
    _stations.push_back(station);
    return station;
}

void StationField::remove(ecs::Registry& registry, ecs::Entity station) {
    registry.destroy(station);
    std::erase(_stations, station);
}

bool StationField::isNear(const ecs::Registry& registry, const std::array<std::int32_t, 3>& feet,
                          data::StationKind kind) const {
    return std::ranges::any_of(_stations, [&](ecs::Entity entity) {
        const Station* station = registry.get<Station>(entity);
        const Placement* placement = registry.get<Placement>(entity);
        return station && placement && station->kind == kind &&
               server::within(feet, placement->position);
    });
}

std::optional<ecs::Entity>
StationField::within(const ecs::Registry& registry, net::EntityId id,
                     const std::array<std::int32_t, 3>& feet) const {
    for (const ecs::Entity entity : _stations) {
        const NetworkEntity* network = registry.get<NetworkEntity>(entity);
        const Placement* placement = registry.get<Placement>(entity);
        if (network && placement && network->id == id) {
            return server::within(feet, placement->position) ? std::optional(entity) : std::nullopt;
        }
    }
    return std::nullopt;
}

std::optional<ecs::Entity> StationField::aimedAt(const ecs::Registry& registry,
                                                 const std::array<std::int32_t, 3>& feet,
                                                 std::uint16_t yaw) const {
    std::optional<ecs::Entity> best;
    std::int64_t bestDistance = std::numeric_limits<std::int64_t>::max();
    for (const ecs::Entity entity : _stations) {
        const Station* station = registry.get<Station>(entity);
        const Placement* placement = registry.get<Placement>(entity);
        if (!station || !placement || station->fixed ||
            !isWithinReach(feet, yaw, placement->position)) {
            continue;
        }
        const std::int64_t distance = horizontalDistanceSquared(feet, placement->position);
        if (distance < bestDistance) {
            best = entity;
            bestDistance = distance;
        }
    }
    return best;
}

std::vector<data::PlacedStation> StationField::placed(const ecs::Registry& registry) const {
    std::vector<data::PlacedStation> found;
    for (const ecs::Entity entity : _stations) {
        const Station* station = registry.get<Station>(entity);
        const Placement* placement = registry.get<Placement>(entity);
        if (station && placement) {
            found.push_back(describe(*station, *placement));
        }
    }
    return found;
}

void StationField::appendObstacles(const ecs::Registry& registry,
                                   std::vector<sim::Obstacle>& obstacles) const {
    for (const data::PlacedStation& station : placed(registry)) {
        data::appendStationObstacles(station, obstacles);
    }
}

void StationField::appendNearby(const ecs::Registry& registry,
                                const std::array<std::int32_t, 3>& around,
                                std::vector<net::EntityState>& entities, std::size_t limit) const {
    const std::int64_t radius = kSnapshotRadius;
    for (const ecs::Entity entity : _stations) {
        const Station* station = registry.get<Station>(entity);
        const Placement* placement = registry.get<Placement>(entity);
        const NetworkEntity* network = registry.get<NetworkEntity>(entity);
        if (entities.size() >= limit) {
            return;
        }
        if (station && placement && network &&
            horizontalDistanceSquared(around, placement->position) <= radius * radius) {
            entities.push_back({network->id, net::EntityKind::Station, placement->position,
                                placement->yaw, static_cast<std::uint8_t>(station->kind)});
        }
    }
}

std::optional<net::EntityId> StationField::freeId(const ecs::Registry& registry) const {
    std::array<bool, kMaxStations> used{};
    for (const ecs::Entity entity : _stations) {
        if (const NetworkEntity* network = registry.get<NetworkEntity>(entity)) {
            used[std::size_t{network->id} - net::kFirstStationEntity] = true;
        }
    }
    const auto free = std::ranges::find(used, false);
    if (free == used.end()) {
        return std::nullopt;
    }
    return static_cast<net::EntityId>(net::kFirstStationEntity + (free - used.begin()));
}

} // namespace odyssee::server
