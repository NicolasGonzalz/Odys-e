// Les indices sur la vraie carte (data/story.txt) : chacun près de son marqueur, à un endroit où l'on va à pied ; les codes
// des bunkers écrits en ville sont ceux qui ouvrent.
#include "StreetWalk.hpp"
#include "story/ClueField.hpp"
#include "resources/ResourceComponents.hpp"

#include "odyssee/data/StoryCatalog.hpp"
#include "odyssee/quest/Mechanism.hpp"
#include "odyssee/world/WorldFileLoader.hpp"

#include <doctest/doctest.h>

#include <algorithm>
#include <ostream> // doctest affiche des string_view : MSVC exige la définition du flux
#include <string>

using namespace odyssee;

namespace {

data::StoryCatalog realStory() {
    auto read = data::StoryCatalog::fromDirectory(std::string(ODYSSEE_SOURCE_DIR) + "/data");
    REQUIRE_MESSAGE(read.catalog, (read.error ? read.error->describe() : ""));
    return std::move(*read.catalog);
}

std::string inMeters(const std::array<std::int32_t, 3>& at) {
    return std::to_string(at[0] / 256) + ", " + std::to_string(at[1] / 256) + ", " + std::to_string(at[2] / 256);
}

} // namespace

TEST_CASE("Indices : tous posés près de leur lieu et accessibles sur la vraie carte") {
    auto decoded = world::loadWorldFile(ODYSSEE_SOURCE_DIR "/tools/worldgen/output/odyssee.world");
    if (!decoded.world) {
        MESSAGE("carte réelle absente (git lfs pull) : test sauté");
        return;
    }
    const auto spawn = world::findPlayerSpawn(*decoded.world);
    REQUIRE(spawn);
    const world::WorldTerrain terrain(std::move(*decoded.world));
    const auto& markers = terrain.world().markers;
    const data::StoryCatalog story = realStory();

    for (const data::ClueDef& clue : story.clues()) {
        const bool known = clue.place.empty() || std::ranges::find(markers, clue.place, &world::Marker::id) != markers.end();
        CHECK_MESSAGE(known, clue.key, " : pas de marqueur ", clue.place);
    }
    server::ecs::Registry registry;
    server::ClueField field;
    REQUIRE(field.place(registry, story, terrain, markers, spawn->position) == story.clues().size());
    registry.each<server::ClueNode, server::Placement>([&](server::ecs::Entity, const server::ClueNode& node, const server::Placement& placed) {
        const auto& at = placed.position;
        CHECK_MESSAGE(!terrain.isSolid(at[0], at[1], at[2] + 64, at[2] + 256), story.clue(node.clue)->key, " dans un mur : ", inMeters(at));
        CHECK_MESSAGE(tests::reachesStreet(terrain, at), story.clue(node.clue)->key, " inaccessible : ", inMeters(at));
    });
}

TEST_CASE("Indices : le code de chaque bunker est écrit dans un indice de la ville") {
    const data::StoryCatalog story = realStory();
    int vaults = 0;
    for (const quest::Mechanism& mechanism : quest::mechanisms()) {
        if (mechanism.kind != quest::MechanismKind::Keypad) {
            continue;
        }
        ++vaults;
        const std::string code = std::to_string(mechanism.code);
        CHECK(code.size() == 4);
        CHECK_MESSAGE(std::ranges::count_if(story.clues(), [&](const data::ClueDef& clue) {
            return clue.zone == 2 && clue.text.find(code) != std::string::npos;
        }) == 1, "code de ", mechanism.id);
    }
    CHECK(vaults == 5);
}
