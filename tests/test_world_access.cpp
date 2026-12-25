// La vraie carte se parcourt à pied : un joueur simulé (mêmes pas que le serveur, murs et décor compris) suit les
// chemins qui mènent aux arènes des boss (docs/BOSS.md). Un rocher ou une pente mal placés font échouer ce test.
#include "odyssee/net/Quantize.hpp"
#include "odyssee/quest/Barriers.hpp"
#include "odyssee/sim/Movement.hpp"
#include "odyssee/sim/ObstacleTerrain.hpp"
#include "odyssee/world/WorldFileLoader.hpp"
#include "odyssee/world/WorldTerrain.hpp"

#include <doctest/doctest.h>

#include <algorithm>
#include <cmath>
#include <cstdint>
#include <string>
#include <utility>
#include <vector>

using namespace odyssee;

namespace {

struct Point {
    float x = 0, y = 0; ///< mètres, x vers l'est, y vers le sud
};

constexpr float kReachedM = 2.0F;
constexpr int kCheckTicks = 20;         ///< toutes les secondes : a-t-il avancé ?
constexpr int kMaxTicksPerPoint = 6000; ///< cinq minutes par étape
constexpr float kRadToDeg = 57.29578F;

/// Fichier en Git LFS : absent des machines (et de la CI) qui ne l'ont pas téléchargé.
bool hasRealWorld() {
    static const bool present = world::loadWorldFile(ODYSSEE_SOURCE_DIR "/tools/worldgen/output/odyssee.world").world.has_value();
    if (!present) {
        MESSAGE("carte réelle absente (git lfs pull) : test sauté");
    }
    return present;
}

const world::WorldTerrain& realTerrain() {
    static const world::WorldTerrain terrain = [] {
        auto loaded = world::loadWorldFile(ODYSSEE_SOURCE_DIR "/tools/worldgen/output/odyssee.world");
        REQUIRE(loaded.world);
        return world::WorldTerrain(std::move(*loaded.world));
    }();
    return terrain;
}

/// Marche vers un point comme un joueur : tout droit, et de côté un moment quand quelque chose l'arrête.
class Walker {
  public:
    Walker(Point start, float heightAboveGround = 0.0F) {
        _state.position = {net::quantizePosition(start.x), net::quantizePosition(start.y), 0};
        _state.position[2] = realTerrain().groundHeight(_state.position[0], _state.position[1]) +
                             net::quantizePosition(heightAboveGround);
    }

    /// Sous la montagne : la hauteur (m) est donnée, le relief est au-dessus.
    static Walker inside(Point start, float floorM) {
        Walker walker(start);
        walker._state.position[2] = net::quantizePosition(floorM + 0.05F);
        return walker;
    }

    /// Les murs de la trame en plus de la carte.
    void feel(const sim::Terrain& terrain) { _terrain = &terrain; }

    [[nodiscard]] bool walkTo(Point goal) {
        float best = distanceTo(goal);
        for (int tick = 0; tick < kMaxTicksPerPoint; ++tick) {
            if (distanceTo(goal) < kReachedM) {
                return true;
            }

            stepTowards(goal);
            if (tick % kCheckTicks == kCheckTicks - 1) {
                chooseDetour(best - distanceTo(goal));
                best = std::min(best, distanceTo(goal));
            }
        }
        return false;
    }

    [[nodiscard]] float x() const { return net::dequantizePosition(_state.position[0]); }
    [[nodiscard]] float y() const { return net::dequantizePosition(_state.position[1]); }
    [[nodiscard]] float z() const { return net::dequantizePosition(_state.position[2]); }
    [[nodiscard]] int detours() const { return _detours; }

  private:
    [[nodiscard]] float distanceTo(Point goal) const { return std::hypot(goal.x - x(), goal.y - y()); }

    void stepTowards(Point goal) {
        net::InputCommand input;
        input.moveForward = 127;
        const float side = _detourSeconds > 0 ? _side * 75.0F : 0.0F;
        input.yaw = net::quantizeYaw(std::atan2(goal.y - y(), goal.x - x()) * kRadToDeg + side);
        _state = sim::step(_state, input, *_terrain);
    }

    /// Arrêté : un détour, une fois à droite, une fois à gauche, de plus en plus long.
    void chooseDetour(float gained) {
        if (_detourSeconds > 0) {
            --_detourSeconds;
        } else if (gained < 0.5F) {
            _length = _length % 8 + 1;
            _detourSeconds = _length;
            _side = -_side;
            ++_detours;
        } else {
            _length = 0;
        }
    }

    sim::PlayerState _state;
    const sim::Terrain* _terrain = &realTerrain();
    int _detourSeconds = 0, _length = 0, _detours = 0;
    float _side = 1.0F;
};

void checkRoute(Walker& walker, const std::vector<Point>& route) {
    for (const Point goal : route) {
        const bool arrived = walker.walkTo(goal);
        CHECK_MESSAGE(arrived, "bloqué en ", walker.x(), ", ", walker.y(), ", ", walker.z(), " vers ", goal.x, ", ", goal.y);
        if (!arrived) {
            return;
        }
    }
    MESSAGE("arrivé à ", walker.z(), " m, ", walker.detours(), " détours");
}

/// Point d'un modèle posé en `origin`, tourné de `yaw` degrés.
Point placed(Point origin, float yaw, float along, float across = 0.0F) {
    const float c = std::cos(yaw / kRadToDeg), s = std::sin(yaw / kRadToDeg);
    return {origin.x + along * c - across * s, origin.y + along * s + across * c};
}

} // namespace

TEST_CASE("Accès : de la ville à la Sentinelle par le col enneigé, puis à la mine du Foreur") {
    if (!hasRealWorld()) {
        return;
    }
    Walker walker({1300, 1388});
    checkRoute(walker, {{1125, 1300}, {1050, 1050}, {825, 825}, {670, 730}, {588, 650}});
    checkRoute(walker, {{670, 730}, {700, 600}, {690, 470}, {668, 340}, {650, 225}, {622, 212}});

    const Point mine{610, 210};
    checkRoute(walker, {placed(mine, 10, -10), placed(mine, 10, -24)});
    checkRoute(walker, {placed(mine, 10, -10), {622, 212}}); // et il ressort
}

TEST_CASE("Accès : on entre dans le cercle de racines par la brèche") {
    if (!hasRealWorld()) {
        return;
    }
    const Point clearing{3412, 1450};
    Walker walker(placed(clearing, 198, 70));
    checkRoute(walker, {placed(clearing, 198, 43), placed(clearing, 198, 30)});
}

TEST_CASE("Accès : on tombe dans la cave du Décontamineur et on remonte par l'escalier") {
    if (!hasRealWorld()) {
        return;
    }
    const Point cellar{3351.1F, 1469.8F};
    Walker walker(cellar, 1.0F);
    checkRoute(walker, {placed(cellar, 162, -5)});
    const float floor = walker.z();

    checkRoute(walker, {placed(cellar, 162, 11), placed(cellar, 162, 27)});
    CHECK(walker.z() > floor + 6.0F);
}

TEST_CASE("Accès : la place du fourgon s'ouvre sur ses trois rues") {
    if (!hasRealWorld()) {
        return;
    }
    const Point square{2025, 1300};
    for (const float gate : {0.0F, 90.0F, 180.0F}) {
        CAPTURE(gate);
        Walker walker(placed(square, gate, 60));
        checkRoute(walker, {placed(square, gate, 44), placed(square, gate, 34)});
    }
}

TEST_CASE("Accès : on entre dans chaque grotte et on en ressort") {
    if (!hasRealWorld()) {
        return;
    }
    struct Cave {
        Point at;
        float yaw = 0;
    };
    // world_layout.json, « caves ».
    const std::vector<Cave> caves = {
        {{370, 1858}, 97}, // grotte_01
        {{1058, 1650}, 108}, // grotte_02
        {{1282, 1250}, 53}, // grotte_03
        {{1362, 722}, -12}, // grotte_04
        {{3570, 418}, 11}, // grotte_05
        {{482, 1218}, 84}, // grotte_06
        {{610, 210}, 10}, // grotte_07
        {{306, 642}, 114}, // grotte_08
        {{1430, 2430}, 20}, // butte_01
        {{1550, 1470}, 90}, // butte_02
        {{3390, 990}, 90}, // butte_03
    };
    for (const Cave& cave : caves) {
        CAPTURE(cave.at.x);
        CAPTURE(cave.at.y);
        Walker walker(placed(cave.at, cave.yaw, 14));
        checkRoute(walker, {placed(cave.at, cave.yaw, 5), placed(cave.at, cave.yaw, -6), placed(cave.at, cave.yaw, 14)});
        CHECK(walker.detours() == 0); // rien n'arrête celui qui marche tout droit
    }
}

TEST_CASE("Accès : l'avant-poste, les hangars, et la glace du lac qui porte") {
    if (!hasRealWorld()) {
        return;
    }
    Walker lake({1125, 1300});
    checkRoute(lake, {{1040, 1290}, {960, 1250}, {875, 1250}});
    CHECK(lake.z() == doctest::Approx(0.25F).epsilon(0.05));
    checkRoute(lake, {{840, 1340}, {822, 1415}, {817, 1429}, {800, 1429}}); // du lac au hangar
    checkRoute(lake, {{783, 1430}});                                       // qu'on traverse

    const Point hut{724, 780};
    Walker outpost({760, 805});
    checkRoute(outpost, {placed(hut, 25, 6), placed(hut, 25, 0.8F)});
    checkRoute(outpost, {placed(hut, 25, 6)}); // et on ressort
}

TEST_CASE("Accès : la crête du barrage par ses deux escaliers, et le poste de la station de dispersion") {
    if (!hasRealWorld()) {
        return;
    }
    constexpr float kCrestM = 9.0F;
    const Point dam{2925, 1987};
    for (const float side : {-1.0F, 1.0F}) {
        const float across = 11.3F + side * 90.0F; // le long du mur, vers chaque rive
        Walker walker(placed(dam, across, 50));
        checkRoute(walker, {placed(dam, across, 45), placed(dam, across, 31), placed(dam, across, 21)});
        CHECK(walker.z() > kCrestM - 0.5F);
        checkRoute(walker, {placed(placed(dam, across, 21), 11.3F, 3)}); // dans la cabane des vannes
        checkRoute(walker, {placed(dam, across, 21), placed(dam, across, 45)});
    }

    const Point station{3055, 1895};
    Walker walker(placed(station, 0, 24));
    checkRoute(walker, {placed(station, 0, 12), placed(station, 0, 7), placed(station, 0, 24)});
    CHECK(walker.detours() == 0);
}

TEST_CASE("Accès : le quai du grand bunker, du palier de la Grande Porte jusque dans le wagon") {
    if (!hasRealWorld()) {
        return;
    }
    const Point quay{588, 506}; // tools/worldgen/odyssee_world/grand_bunker.py, SITES ; +x vers la porte
    Walker walker(placed(quay, 90, 66)); // dehors, dans la neige, la porte ouverte
    checkRoute(walker, {placed(quay, 90, 58), placed(quay, 90, 54), placed(quay, 90, 47)});
    CHECK(walker.detours() == 0);
    checkRoute(walker, {placed(quay, 90, 28), placed(quay, 90, 9), placed(quay, 90, -3), placed(quay, 90, -8.6F)});
    CHECK(walker.z() == doctest::Approx(164).epsilon(0.002));
    checkRoute(walker, {placed(quay, 90, -3), placed(quay, 90, 10), placed(quay, 90, 47)});
    CHECK(walker.z() == doctest::Approx(180).epsilon(0.002)); // et on remonte
    checkRoute(walker, {placed(quay, 90, 66)});
}

TEST_CASE("Accès : le coeur du grand bunker, ses trois ailes, la salle de contrôle et le tunnel") {
    if (!hasRealWorld()) {
        return;
    }
    constexpr float kFloorM = 40, kDeckM = 47;
    const auto at = [](float x, float north) { return Point{1215 + x, 520 - north}; };
    Walker walker = Walker::inside(at(-52.6F, 0), kFloorM);
    checkRoute(walker, {at(-45, 0), at(-25, 0)});                                                         // du wagon au hall
    checkRoute(walker, {at(-15, 8), at(-15, 20), at(-25, 23), at(-15, 24), at(-15, 8)});                  // les casernes
    checkRoute(walker, {at(0, 8), at(17, 8), at(17, 20), at(13.8F, 21), at(13.8F, 33), at(17, 20), at(17, 8)}); // le tableau électrique
    checkRoute(walker, {at(0, 8), at(0, -8), at(0, -23), at(-16, -23), at(0, -23), at(0, -34), at(0, -8)}); // la stase
    CHECK(walker.z() == doctest::Approx(kFloorM).epsilon(0.01));

    checkRoute(walker, {at(-28, -7), at(-29, -12.6F), at(-24, -11.8F), at(-11, -11.6F), at(28.5F, -11.6F), at(28.5F, 0), at(37, 0)});
    CHECK(walker.z() == doctest::Approx(kDeckM).epsilon(0.01)); // au pied du levier
    checkRoute(walker, {at(41, 7.4F), at(51.5F, 7.4F), at(51.5F, 19)});
    checkRoute(walker, {at(60, 14), at(81.5F, 11), at(95, 11), at(112, 11)});
    CHECK(walker.z() == doctest::Approx(kFloorM).epsilon(0.01));
    checkRoute(walker, {at(119.5F, 11), at(150, 11), at(180, 11), at(191, 11), at(206, 11)}); // la galerie, puis la zone 5
    checkRoute(walker, {at(191, 11), at(150, 11), at(112, 11)}); // et on revient par là
    CHECK(walker.z() == doctest::Approx(kFloorM).epsilon(0.01));
}

TEST_CASE("Accès : la trame ferme la Grande Porte, les racines du tunnel et toute la muraille, puis les ouvre") {
    if (!hasRealWorld()) {
        return;
    }
    sim::ObstacleTerrain terrain(realTerrain(), world::WorldTerrain::kPlayerRadius);
    terrain.setBarriers(quest::closedBarriers(realTerrain().world().markers, {}));

    Walker visitor({588, 572});
    visitor.feel(terrain);
    CHECK_FALSE(visitor.walkTo({588, 553}));
    Walker prisoner = Walker::inside({1327, 509}, 40);
    prisoner.feel(terrain);
    CHECK_FALSE(prisoner.walkTo({1345, 509}));

    const std::vector<std::pair<Point, Point>> crossings{{{1700, 905}, {1700, 845}}, {{2500, 945}, {2500, 880}}, {{3300, 930}, {3300, 860}}};
    for (const auto& [outside, beyond] : crossings) {
        Walker walker(outside);
        walker.feel(terrain);
        CHECK_FALSE_MESSAGE(walker.walkTo(beyond), "passé en ", walker.x(), ", ", walker.y());
    }

    terrain.setBarriers(quest::closedBarriers(realTerrain().world().markers, quest::Milestones{0xFFFF}));
    visitor.feel(terrain);
    CHECK(visitor.walkTo({588, 553}));
    prisoner.feel(terrain);
    CHECK(prisoner.walkTo({1345, 509}));
}

TEST_CASE("Accès : chaque bunker à code est fermé, puis on entre jusqu'au fond de la salle") {
    if (!hasRealWorld()) {
        return;
    }
    const auto& markers = realTerrain().world().markers;
    sim::ObstacleTerrain terrain(realTerrain(), world::WorldTerrain::kPlayerRadius);
    const auto spotOf = [&](const std::string& id) {
        const auto found = std::ranges::find(markers, id, &world::Marker::id);
        REQUIRE(found != markers.end());
        return Point{net::dequantizePosition(found->position[0]), net::dequantizePosition(found->position[1])};
    };
    for (const std::string cave : {"grotte_02", "grotte_04", "grotte_06", "grotte_08", "butte_02"}) {
        CAPTURE(cave);
        const Point chest = spotOf(cave + "/caisse_tech_1");
        const Point mouth = spotOf(cave); // l'entrée du tunnel
        const float length = std::hypot(mouth.x - chest.x, mouth.y - chest.y);
        const Point before{chest.x + (mouth.x - chest.x) * 3 / length, chest.y + (mouth.y - chest.y) * 3 / length};
        const auto floor = std::ranges::find(markers, cave, &world::Marker::id)->position[2];
        Walker walker = Walker::inside(mouth, net::dequantizePosition(floor) + 0.3F);

        terrain.setBarriers(quest::closedBarriers(markers, {}));
        walker.feel(terrain);
        CHECK_FALSE(walker.walkTo(before));
        terrain.setBarriers(quest::closedBarriers(markers, quest::Milestones{0xFFFF}));
        walker.feel(terrain);
        CHECK(walker.walkTo(before));
    }
}
