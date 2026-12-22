#include "odyssee/client/SnapshotObstacles.hpp"

#include "odyssee/data/ResourceObstacle.hpp"

namespace odyssee::client {

std::vector<sim::Obstacle> snapshotObstacles(const net::Snapshot& snapshot,
                                             const data::ResourceCatalog& types) {
    std::vector<sim::Obstacle> found;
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
