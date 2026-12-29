// Butin de la ville sur la vraie carte : les meubles qui donnent le pied-de-biche et les armes sont
// posés, et on peut marcher de la rue jusqu'à eux.
#include "StreetWalk.hpp"

#include "odyssee/world/WorldFileLoader.hpp"
#include "odyssee/world/WorldTerrain.hpp"

#include <doctest/doctest.h>

#include <ostream> // doctest affiche des string_view : MSVC exige la définition du flux
#include <string>
#include <string_view>
#include <utility>

using namespace odyssee;

namespace {

using tests::reachesStreet;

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
