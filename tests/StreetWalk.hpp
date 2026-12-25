// Un chemin sans saut entre une chose posée sur la vraie carte et le dehors : partagé par les tests de butin et d'indices.
#pragma once

#include "resources/HarvestReach.hpp"

#include "odyssee/sim/Movement.hpp"
#include "odyssee/world/WorldTerrain.hpp"

#include <array>
#include <cstdint>
#include <optional>
#include <queue>
#include <set>
#include <utility>
#include <vector>

namespace odyssee::tests {

inline constexpr std::int32_t kMeter = 256;
inline constexpr std::int32_t kCell = kMeter / 4;    ///< pas de la recherche de chemin
inline constexpr std::int32_t kStreet = 12 * kMeter; ///< à cette distance du meuble, on est sorti
inline constexpr std::int32_t kSearch = 16 * kMeter; ///< on ne cherche pas plus loin
/// Marche franchie sans sauter, et place qu'il faut au-dessus : celles du joueur.
inline constexpr std::int32_t kStep = sim::kDefaultTuning.stepHeight;
inline constexpr std::int32_t kBodyHeight = sim::kDefaultTuning.height;

using Position = std::array<std::int32_t, 3>;

/// Où l'on tient debout en (x, y) en venant de la hauteur z, s'il y a la place.
inline std::optional<Position> standAt(const world::WorldTerrain& terrain, std::int32_t x, std::int32_t y,
                                std::int32_t z) {
    const std::int32_t ground = terrain.groundBelow(x, y, z + kStep);
    if (ground < z - kStep || terrain.isSolid(x, y, ground, ground + kBodyHeight)) {
        return std::nullopt;
    }
    return Position{x, y, ground};
}

/// Les places devant le meuble, à son étage, d'où on peut le frapper en le regardant.
inline std::vector<Position> placesBefore(const world::WorldTerrain& terrain, const Position& target) {
    std::vector<Position> places;
    for (std::int32_t dx = -8; dx <= 8; ++dx) {
        for (std::int32_t dy = -8; dy <= 8; ++dy) {
            const auto place =
                standAt(terrain, target[0] + dx * kCell, target[1] + dy * kCell, target[2]);
            if (place && server::horizontalDistanceSquared(*place, target) <=
                             std::int64_t{server::kHarvestReach} * server::kHarvestReach) {
                places.push_back(*place);
            }
        }
    }
    return places;
}

/// Vrai si un chemin sans saut relie une de ces places à la rue. Ce qui se descend se remonte.
inline bool reachesStreet(const world::WorldTerrain& terrain, const Position& target) {
    std::queue<Position> open;
    std::set<std::pair<std::int32_t, std::int32_t>> seen;
    for (const Position& place : placesBefore(terrain, target)) {
        open.push(place);
        seen.insert({place[0], place[1]});
    }
    while (!open.empty()) {
        const Position at = open.front();
        open.pop();
        const std::int64_t away = server::horizontalDistanceSquared(at, target);
        if (away >= std::int64_t{kStreet} * kStreet) {
            return true;
        }
        for (const auto& [dx, dy] : {std::pair{kCell, 0}, {-kCell, 0}, {0, kCell}, {0, -kCell}}) {
            const auto next = standAt(terrain, at[0] + dx, at[1] + dy, at[2]);
            if (next && server::horizontalDistanceSquared(*next, target) <
                            std::int64_t{kSearch} * kSearch &&
                seen.insert({(*next)[0], (*next)[1]}).second) {
                open.push(*next);
            }
        }
    }
    return false;
}

} // namespace odyssee::tests
