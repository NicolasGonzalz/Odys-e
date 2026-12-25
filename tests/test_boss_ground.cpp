// Les boss dans leur vraie arène, murs et décor compris : ils se battent dix minutes contre un joueur qui court partout, sans
// jamais rester plantés dans un obstacle ni entrer dans les murs (docs/BOSS.md).
#include "boss/BossLair.hpp"
#include "boss/BossMotion.hpp"

#include "odyssee/net/Quantize.hpp"
#include "odyssee/world/WorldFileLoader.hpp"
#include "odyssee/world/WorldTerrain.hpp"

#include <doctest/doctest.h>

#include <algorithm>
#include <array>
#include <cmath>
#include <random>
#include <string>
#include <string_view>
#include <utility>
#include <vector>

using namespace odyssee;
using namespace odyssee::server;

namespace {

constexpr int kFightTicks = 10 * 60 * static_cast<int>(kTickRate);
constexpr int kStuckTicks = 5 * static_cast<int>(kTickRate); ///< aussi longtemps au même endroit en marchant : coincé
constexpr double kRunner = 5.0;                             ///< m/s
constexpr double kFar = 9.0;                                ///< plus près, il n'a pas à avancer

const std::optional<world::WorldFile>& realWorld() {
    static const auto loaded = world::loadWorldFile(ODYSSEE_SOURCE_DIR "/tools/worldgen/output/odyssee.world").world;
    if (!loaded) {
        MESSAGE("carte réelle absente (git lfs pull) : test sauté");
    }
    return loaded;
}

/// Un joueur qui court d'un point à l'autre de l'arène, et s'arrête parfois derrière un abri.
class Runner {
  public:
    Runner(const BossLair& lair, const sim::Terrain& terrain) : _lair(lair), _terrain(terrain), _at(bodyOf(lair).home) { choose(); }

    Fighter step() {
        if (_wait > 0) {
            --_wait;
        } else if (flatDistance(_at, _goal) < 0.5) {
            _wait = std::uniform_int_distribution<int>(0, 160)(_dice);
            choose();
        }
        if (_wait == 0) {
            _at = moved(_at, headingTo(_at, _goal), kRunner / kTickRate);
        }
        return {0, _at, true, false};
    }

  private:
    void choose() {
        const Spot home = bodyOf(_lair).home;
        for (int tries = 0; tries < 200; ++tries) {
            std::uniform_real_distribution<double> any(-45.0, 45.0);
            Spot at{home.x + any(_dice), home.y + any(_dice), home.z};
            const auto high = toUnits({at.x, at.y, at.z + 2.0});
            at.z = _terrain.groundBelow(high[0], high[1], high[2]) / 256.0;
            const auto feet = toUnits(at);
            if (enclosureOf(_lair).holds(feet) && !_terrain.isSolid(feet[0], feet[1], feet[2] + 64, feet[2] + 460)) {
                _goal = at;
                return;
            }
        }
        FAIL("aucun point libre dans l'arène");
    }

    const BossLair& _lair;
    const sim::Terrain& _terrain;
    std::minstd_rand _dice{7};
    Spot _at;
    Spot _goal;
    int _wait = 0;
};

struct Record {
    int longestStuck = 0;   ///< ticks
    int stuckTicks = 0;
    int inWalls = 0;        ///< ticks où son corps mord dans un obstacle
    int longestInWalls = 0;
    double walked = 0.0;
    int homeCrowding = 0;
    std::array<int, 32> moves{}; ///< ticks passés dans chaque mouvement
};

/// La Mère est enracinée : elle ne marche jamais.
Record fight(BossLair& lair, std::string_view marker, const sim::Terrain& terrain) {
    Record record;
    record.homeCrowding = crowding(bodyOf(lair).shape, bodyOf(lair).home, bodyOf(lair).yaw, terrain);
    Runner runner(lair, terrain);
    Spot anchor = bodyOf(lair).at;
    int still = 0;
    int inside = 0;
    for (int tick = 0; tick < kFightTicks; ++tick) {
        const Fighter fighter = runner.step();
        const Spot before = bodyOf(lair).at;
        think(lair, {&fighter, 1}, terrain);
        const Boss& boss = bodyOf(lair);
        ++record.moves[moveOf(lair) % 32];
        record.walked += flatDistance(before, boss.at);

        const bool walking = marker != "mere_des_marais" && moveOf(lair) == common_move::Walk && flatDistance(boss.at, boss.lastSeen) > kFar;
        if (flatDistance(anchor, boss.at) > 0.6) {
            anchor = boss.at;
            still = 0;
        }
        still += walking ? 1 : 0;
        record.longestStuck = std::max(record.longestStuck, still);
        record.stuckTicks += still > kStuckTicks ? 1 : 0;

        const bool bites = crowding(boss.shape, boss.at, boss.yaw, terrain) > 0;
        inside = bites ? inside + 1 : 0;
        record.inWalls += bites ? 1 : 0;
        record.longestInWalls = std::max(record.longestInWalls, inside);
    }
    return record;
}

} // namespace

TEST_CASE("Boss : aucun ne se coince ni n'entre dans le décor de son arène") {
    if (!realWorld()) {
        return;
    }
    const world::WorldTerrain terrain(*realWorld());
    int seen = 0;
    for (const world::Marker& marker : realWorld()->markers) {
        const double yaw = net::dequantizeYaw(marker.yaw) * kDegree;
        auto lair = marker.kind == world::MarkerKind::Boss ? lairOf(marker.id, toSpot(marker.position), yaw, net::kFirstBossEntity)
                                                           : std::nullopt;
        if (!lair) {
            continue;
        }
        ++seen;
        CAPTURE(marker.id);
        const Record record = fight(*lair, marker.id, terrain);
        MESSAGE(marker.id, " : ", record.walked, " m, immobile en marche au plus ", record.longestStuck, " ticks (", record.stuckTicks,
                " coincé), dans un mur ", record.inWalls, " ticks (", record.longestInWalls, " d'affilée), au repos ", record.homeCrowding);
        std::string spent;
        for (std::size_t k = 0; k < record.moves.size(); ++k) {
            spent += record.moves[k] > 0 ? std::to_string(k) + ":" + std::to_string(record.moves[k]) + " " : "";
        }
        MESSAGE("mouvements ", spent);
        CHECK((record.walked > 60.0 || marker.id == "mere_des_marais"));
        CHECK(record.stuckTicks == 0);
        CHECK(record.longestInWalls < static_cast<int>(kTickRate));
        CHECK(record.inWalls < kFightTicks / 50);
        CHECK(record.homeCrowding == 0);
    }
    CHECK(seen == 5);
}
