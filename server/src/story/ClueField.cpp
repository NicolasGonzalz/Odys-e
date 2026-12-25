#include "story/ClueField.hpp"

#include "resources/HarvestReach.hpp"
#include "resources/ResourceComponents.hpp"

#include "odyssee/core/Log.hpp"

#include <algorithm>
#include <utility>

namespace odyssee::server {

namespace {

constexpr log::Logger kLog{"histoire"};
constexpr std::int32_t kUnitsPerMeter = 256;
constexpr std::int32_t kTwoMeters = 2 * kUnitsPerMeter;

/// D'où se compte la position de l'indice : son marqueur, à défaut le point d'apparition.
ClueField::Position originOf(const data::ClueDef& clue, std::span<const world::Marker> places,
                             const ClueField::Position& spawn) {
    const auto found = clue.place.empty() ? places.end() : std::ranges::find(places, clue.place, &world::Marker::id);
    if (found != places.end()) {
        return found->position;
    }
    if (!clue.place.empty() && !places.empty()) {
        kLog.warn("indice « {} » : la carte n'a pas de lieu « {} »", clue.key, clue.place);
    }
    return spawn;
}

/// Au sol sous `at` : le plancher, sous un toit ou sous terre ; à défaut, le relief.
ClueField::Position settled(const sim::Terrain& terrain, const ClueField::Position& at) {
    const std::int32_t below = terrain.groundBelow(at[0], at[1], at[2] + kTwoMeters);
    return {at[0], at[1], below != sim::kNoGround ? below : terrain.groundHeight(at[0], at[1])};
}

} // namespace

std::size_t ClueField::place(ecs::Registry& registry, const data::StoryCatalog& story,
                             const sim::Terrain& terrain, std::span<const world::Marker> places,
                             const Position& spawn) {
    for (const data::ClueDef& clue : story.clues()) {
        Position at = originOf(clue, places, spawn);
        for (std::size_t axis = 0; axis < at.size(); ++axis) {
            at[axis] += clue.offset[axis] * kUnitsPerMeter;
        }
        const ecs::Entity entity = registry.create();
        registry.add<ClueNode>(entity, ClueNode{clue.id});
        registry.add<Placement>(entity, Placement{settled(terrain, at), 0});
        registry.add<NetworkEntity>(entity, NetworkEntity{static_cast<net::EntityId>(
                                                net::kFirstClueEntity + clue.id.value)});
        _clues.push_back(entity);
    }
    return _clues.size();
}

std::optional<data::ClueId> ClueField::target(const ecs::Registry& registry,
                                              const std::array<std::int32_t, 3>& feet,
                                              std::uint16_t yaw) const {
    std::optional<data::ClueId> best;
    std::int64_t bestDistance = 0;
    for (const ecs::Entity entity : _clues) {
        const Placement* placement = registry.get<Placement>(entity);
        const ClueNode* node = registry.get<ClueNode>(entity);
        if (!placement || !node || !isWithinReach(feet, yaw, placement->position)) {
            continue;
        }
        const std::int64_t distance = horizontalDistanceSquared(feet, placement->position);
        if (!best || distance < bestDistance) {
            best = node->clue;
            bestDistance = distance;
        }
    }
    return best;
}

void ClueField::appendNearby(const ecs::Registry& registry,
                             const std::array<std::int32_t, 3>& around,
                             const std::function<bool(data::ClueId)>& read,
                             std::vector<net::EntityState>& entities, std::size_t limit) const {
    // Les plus proches d'abord ; à distance égale, l'ordre de pose (déterministe).
    std::vector<std::pair<std::int64_t, std::size_t>> inRange;
    const std::int64_t radiusSquared = std::int64_t{kSnapshotRadius} * kSnapshotRadius;
    for (std::size_t i = 0; i < _clues.size(); ++i) {
        const Placement* placement = registry.get<Placement>(_clues[i]);
        const std::int64_t distance =
            placement ? horizontalDistanceSquared(around, placement->position) : radiusSquared + 1;
        if (distance <= radiusSquared) {
            inRange.emplace_back(distance, i);
        }
    }
    std::sort(inRange.begin(), inRange.end());

    for (const auto& [distance, index] : inRange) {
        const ecs::Entity entity = _clues[index];
        const NetworkEntity* network = registry.get<NetworkEntity>(entity);
        const Placement* placement = registry.get<Placement>(entity);
        const ClueNode* node = registry.get<ClueNode>(entity);
        if (entities.size() >= limit) {
            return;
        }
        if (network && placement && node) {
            const auto flags = static_cast<std::uint8_t>(read(node->clue) ? net::kClueRead : 0);
            entities.push_back(net::EntityState{network->id, net::EntityKind::Clue,
                                                placement->position, 0, flags});
        }
    }
}

} // namespace odyssee::server
