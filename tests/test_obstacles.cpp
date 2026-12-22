#include "odyssee/client/SnapshotObstacles.hpp"
#include "odyssee/data/Catalog.hpp"
#include "odyssee/data/ResourceCatalog.hpp"
#include "odyssee/data/ResourceObstacle.hpp"
#include "odyssee/net/Quantize.hpp"
#include "odyssee/sim/Movement.hpp"
#include "odyssee/sim/ObstacleTerrain.hpp"

#include <doctest/doctest.h>

#include <cstdint>
#include <string>

using namespace odyssee;

namespace {

constexpr std::int32_t kMeter = 256;
constexpr std::int32_t kClearance = 90; // rayon du joueur (world::WorldTerrain::kPlayerRadius)

sim::PlayerState standingAt(std::int32_t x, std::int32_t y) {
    sim::PlayerState state;
    state.position = {x, y, 0};
    return state;
}

sim::PlayerState walkEast(sim::PlayerState state, int ticks, const sim::Terrain& terrain) {
    const net::InputCommand east{net::quantizeAxis(1.0f), 0, net::quantizeYaw(0.0f), 0, 0, 0};
    for (int i = 0; i < ticks; ++i) {
        state = sim::step(state, east, terrain);
    }
    return state;
}

} // namespace

TEST_CASE("Obstacles : un tronc arrête le joueur, plus rien une fois abattu") {
    const sim::FlatTerrain ground(0);
    sim::ObstacleTerrain terrain(ground, kClearance);
    const auto trunk = data::resourceObstacle(data::ResourceShape::Tree, {4 * kMeter, 0, 0});
    REQUIRE(trunk.has_value());
    terrain.setObstacles({*trunk});

    const auto blocked = walkEast(standingAt(0, 0), 40, terrain); // 2 s vers le tronc
    CHECK(blocked.position[0] < 4 * kMeter - trunk->radius - kClearance + 1);

    terrain.setObstacles({}); // abattu
    const auto free = walkEast(standingAt(0, 0), 40, terrain);
    CHECK(free.position[0] > 6 * kMeter);
}

TEST_CASE("Obstacles : on monte sur un rocher, on traverse un buisson") {
    const sim::FlatTerrain ground(0);
    const sim::ObstacleTerrain terrain(ground, kClearance);
    sim::ObstacleTerrain withRock(ground, kClearance);
    const auto rock = data::resourceObstacle(data::ResourceShape::Rock, {0, 0, 0});
    REQUIRE(rock.has_value());
    withRock.setObstacles({*rock});

    CHECK(withRock.groundBelow(0, 0, 2 * kMeter) == rock->top);
    CHECK(withRock.isSolid(0, 0, 10, 100));
    CHECK_FALSE(withRock.isSolid(2 * kMeter, 0, 10, 100));
    CHECK_FALSE(data::resourceObstacle(data::ResourceShape::Bush, {0, 0, 0}).has_value());
    CHECK_FALSE(data::resourceObstacle(data::ResourceShape::Pebble, {0, 0, 0}).has_value());
    CHECK(terrain.groundBelow(0, 0, 2 * kMeter) == 0);
}

TEST_CASE("Obstacles : le client tire du snapshot les ressources pleines qui gênent") {
    const std::string dataDir = std::string(ODYSSEE_SOURCE_DIR) + "/data";
    const auto items = data::Catalog::fromDirectory(dataDir);
    REQUIRE(items.catalog.has_value());
    const auto resources = data::ResourceCatalog::fromDirectory(dataDir, *items.catalog);
    REQUIRE(resources.catalog.has_value());
    const data::ResourceCatalog& types = *resources.catalog;
    const auto rank = [&](const char* key) {
        const data::ResourceDef* type = types.find(key);
        REQUIRE(type != nullptr);
        return static_cast<std::uint8_t>(type - types.types().data());
    };

    net::Snapshot snapshot;
    snapshot.entities.push_back({1, net::EntityKind::Resource, {512, 0, 0}, 0, rank("tree")});
    snapshot.entities.push_back(
        {2,
         net::EntityKind::Resource,
         {0, 512, 0},
         0,
         static_cast<std::uint8_t>(rank("rock") | net::kResourceDepleted)}); // épuisé : on passe
    snapshot.entities.push_back({3, net::EntityKind::Player, {0, 0, 0}, 0, 0});

    const auto obstacles = client::snapshotObstacles(snapshot, types);
    REQUIRE(obstacles.size() == 1);
    CHECK(obstacles[0].x == 512);
    CHECK(obstacles[0].y == 0);
}
