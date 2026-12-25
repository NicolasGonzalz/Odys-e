// Butin de la ville sur la vraie carte : les meubles qui donnent le pied-de-biche et les armes sont
// posés, et on peut marcher de la rue jusqu'à eux.
#include "resources/HarvestReach.hpp"

#include "odyssee/sim/Movement.hpp"
#include "odyssee/world/WorldFileLoader.hpp"
#include "odyssee/world/WorldTerrain.hpp"

#include <doctest/doctest.h>

#include <array>
#include <cstdint>
#include <optional>
#include <queue>
#include <set>
#include <string>
#include <string_view>
#include <utility>
#include <vector>

using namespace odyssee;

namespace {

constexpr std::int32_t kMeter = 256;
constexpr std::int32_t kCell = kMeter / 4;    ///< pas de la recherche de chemin
constexpr std::int32_t kStreet = 12 * kMeter; ///< à cette distance du meuble, on est sorti
constexpr std::int32_t kSearch = 16 * kMeter; ///< on ne cherche pas plus loin
/// Marche franchie sans sauter, et place qu'il faut au-dessus : celles du joueur.
constexpr std::int32_t kStep = sim::kDefaultTuning.stepHeight;
constexpr std::int32_t kBodyHeight = sim::kDefaultTuning.height;

using Position = std::array<std::int32_t, 3>;

/// Où l'on tient debout en (x, y) en venant de la hauteur z, s'il y a la place.
std::optional<Position> standAt(const world::WorldTerrain& terrain, std::int32_t x, std::int32_t y,
                                std::int32_t z) {
    const std::int32_t ground = terrain.groundBelow(x, y, z + kStep);
    if (ground < z - kStep || terrain.isSolid(x, y, ground, ground + kBodyHeight)) {
        return std::nullopt;
    }
    return Position{x, y, ground};
}

/// Les places devant le meuble, à son étage, d'où on peut le frapper en le regardant.
std::vector<Position> placesBefore(const world::WorldTerrain& terrain, const Position& target) {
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
bool reachesStreet(const world::WorldTerrain& terrain, const Position& target) {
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

/// Meubles de cette sorte : posés, et accessibles.
std::pair<int, int> countFurniture(const world::WorldTerrain& terrain, std::string_view what) {
    int placed = 0;
    int reachable = 0;
    for (const world::Marker& marker : terrain.world().markers) {
        if (marker.kind != world::MarkerKind::Loot || marker.id.find(what) == std::string::npos) {
            continue;
        }
        ++placed;
        const bool open = reachesStreet(terrain, marker.position);
        reachable += open ? 1 : 0;
        if (!open) {
            MESSAGE("inaccessible : ", marker.id);
        }
    }
    MESSAGE(what, " : ", placed, " posés, ", reachable, " accessibles");
    return {placed, reachable};
}

} // namespace

TEST_CASE("Ville : rayons d'outils et casiers d'armes posés et accessibles sur la vraie carte") {
    // Fichier en Git LFS : absent des machines (et de la CI) qui ne l'ont pas téléchargé.
    auto decoded = world::loadWorldFile(ODYSSEE_SOURCE_DIR "/tools/worldgen/output/odyssee.world");
    if (!decoded.world) {
        MESSAGE("carte réelle absente (git lfs pull) : test sauté");
        return;
    }
    const world::WorldTerrain terrain(std::move(*decoded.world));
    for (const std::string_view what : {"/rayon_outils", "/casier_munitions", "/casier_armes", "hangar_neige", "baraque_neige"}) {
        const auto [placed, reachable] = countFurniture(terrain, what);
        CHECK(placed > 0);
        CHECK(reachable == placed);
    }
}
