#include "odyssee/client/SnapshotObstacles.hpp"

#include "odyssee/data/ResourceObstacle.hpp"
#include "odyssee/data/StationPlacement.hpp"

namespace odyssee::client {

std::vector<data::PlacedStation> snapshotStations(const net::Snapshot& snapshot) {
    std::vector<data::PlacedStation> found;
    for (const net::EntityState& entity : snapshot.entities) {
        const auto kind = entity.kind == net::EntityKind::Station
                              ? data::stationKindFrom(entity.flags)
                              : std::nullopt;
        if (kind) {
            found.push_back({*kind, entity.position, entity.yaw});
        }
    }
    return found;
}

std::vector<sim::Obstacle> snapshotObstacles(const net::Snapshot& snapshot,
                                             const data::ResourceCatalog& types) {
    std::vector<sim::Obstacle> found;
    for (const data::PlacedStation& station : snapshotStations(snapshot)) {
        data::appendStationObstacles(station, found);
    }
    for (const net::EntityState& entity : snapshot.entities) {
        if (entity.kind != net::EntityKind::Resource ||
            (entity.flags & net::kResourceDepleted) != 0) {
            continue;
        }
        const data::ResourceTypeId id{
            static_cast<std::uint8_t>(entity.flags & net::kResourceTypeMask)};
        const data::ResourceDef* type = types.type(id);
        if (type == nullptr) {
            continue;
        }
        if (const auto obstacle = data::resourceObstacle(type->shape, entity.position)) {
            found.push_back(*obstacle);
        }
    }
    return found;
}

} // namespace odyssee::client
