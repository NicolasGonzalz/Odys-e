// Le froid, le gaz toxique et le masque (docs/GAMEPLAY.md § 8).
#include "GameWorld.hpp"
#include "survival/Exposure.hpp"

#include "odyssee/net/Quantize.hpp"
#include "odyssee/world/WorldFileLoader.hpp"

#include <doctest/doctest.h>

#include <string>
#include <vector>

using namespace odyssee;
using server::Air;
using server::Comfort;
using server::ConnectedPlayer;
using server::GameWorld;
using server::Vitals;
using server::VitalsTuning;

namespace {

constexpr std::int32_t kFull = VitalsTuning::kVitalScale;

/// Le même climat partout.
world::Climate everywhere(std::int8_t degrees, std::uint8_t gas) {
    return {2, 2, 1'100'000, std::vector<std::int8_t>(4, degrees), std::vector<std::uint8_t>(4, gas)};
}

struct Outing {
    GameWorld world;
    net::Tick tick = 0;

    explicit Outing(world::Climate climate) {
        auto read = data::Catalog::fromDirectory(std::string(ODYSSEE_SOURCE_DIR) + "/data");
        world.useCatalog(std::move(*read.catalog));
        world.setClimate(std::move(climate));
        world.setSky({{13 * sim::kTicksPerHour, 1}, net::Weather::Clear, 1'000'000});
        world.syncPlayers(std::vector<ConnectedPlayer>{{0, 1, "Ana"}});
    }
    void give(std::string_view key, std::uint16_t count = 1) {
        CHECK(world.giveItem(0, *world.catalog().findItem(key), count) == 0);
    }
    void wait(int seconds, std::uint16_t buttons = 0) {
        for (int i = 0; i < seconds * 20; ++i) {
            net::InputCommand command;
            command.buttons = buttons;
            world.receiveInputs(0, net::InputBatch{++tick, {command}});
            world.step();
        }
    }
    void pressMask() {
        net::InputCommand command;
        command.buttons = static_cast<std::uint16_t>(net::InputButton::Mask);
        world.receiveInputs(0, net::InputBatch{++tick, {command}});
        world.step();
    }
    Vitals vitals() const { return *world.vitalsOf(0); }
};

} // namespace

TEST_CASE("Climat : interpolé entre les points, bordé aux limites ; sans carte, doux et sain") {
    const world::Climate climate{2, 2, 100, {0, 20, 0, 20}, {0, 0, 100, 100}};
    CHECK(climate.temperatureAt(50, 10) == 10);
    CHECK(climate.temperatureAt(-500, 0) == 0);
    CHECK(climate.temperatureAt(500, 100) == 20);
    CHECK(climate.gasAt(0, 25) == 25);
    CHECK(world::Climate{}.temperatureAt(5, 5) == world::kMildTemperature);
    CHECK(world::Climate{}.gasAt(5, 5) == 0);
}

TEST_CASE("Froid : dans la neige on gèle en deux minutes, bien plus lentement en manteau") {
    Outing bare(everywhere(-12, 0));
    bare.wait(60);
    CHECK(bare.vitals().warmth < kFull * 2 / 3);
    CHECK(bare.vitals().health == kFull);
    bare.wait(120);
    CHECK(bare.vitals().warmth == 0);
    CHECK(bare.vitals().health < kFull);

    Outing dressed(everywhere(-12, 0));
    dressed.give("warm_coat");
    dressed.wait(180);
    CHECK(dressed.vitals().warmth > kFull * 3 / 4);
    CHECK(dressed.world.ownVitalsOf(0).temperature == 6);
}

TEST_CASE("Froid : un feu de camp réchauffe, et le beau temps ne coûte rien") {
    Outing camp(everywhere(-12, 0));
    camp.wait(100);
    const std::int32_t cold = camp.vitals().warmth;
    camp.give("campfire");
    camp.wait(1, static_cast<std::uint16_t>(net::InputButton::Secondary));
    camp.wait(10);
    CHECK(camp.vitals().warmth > cold + 20'000);

    Outing spring(everywhere(18, 0));
    spring.wait(60);
    CHECK(spring.vitals().warmth == kFull);
}

TEST_CASE("Gaz : léger, il gêne sans blesser ; mortel, il tue en moins d'une minute") {
    Outing edge(everywhere(18, 25));
    edge.wait(300);
    CHECK(edge.vitals().toxin == server::kMildToxin);
    CHECK(edge.vitals().health == kFull);

    Outing heart(everywhere(18, 100));
    heart.wait(15);
    CHECK(heart.vitals().toxin > kFull / 2);
    CHECK(heart.vitals().health == kFull);
    heart.wait(20);
    CHECK(heart.vitals().health < kFull);
    heart.world.setClimate(everywhere(18, 0));
    heart.wait(60);
    CHECK(heart.vitals().toxin == 0);
}

TEST_CASE("Masque : il faut en avoir un ; il use ses cartouches une à une, puis ne protège plus") {
    Outing heart(everywhere(18, 100));
    heart.pressMask();
    CHECK_FALSE(heart.world.exposureOf(0)->mask.worn);

    heart.give("gas_mask");
    heart.give("mask_filter", 1);
    heart.wait(1);
    heart.pressMask();
    CHECK(heart.world.ownVitalsOf(0).masked);
    heart.wait(120);
    CHECK(heart.vitals().toxin == 0);
    CHECK(heart.world.ownVitalsOf(0).gas == 0);
    CHECK(heart.world.ownVitalsOf(0).filter < 50);

    heart.wait(180); // la première cartouche est finie, celle du sac l'a remplacée
    CHECK(heart.vitals().toxin == 0);
    CHECK(server::countItem(*heart.world.inventoryOf(0),
                            *heart.world.catalog().findItem("mask_filter")) == 0);
    heart.wait(70);
    CHECK(heart.vitals().toxin > 0);
    CHECK(heart.world.ownVitalsOf(0).filter == 0);
}

TEST_CASE("Climat : la vraie carte est froide aux Portes, toxique autour des serres, douce au départ") {
    const auto read =
        world::loadWorldFile(std::string(ODYSSEE_SOURCE_DIR) + "/tools/worldgen/output/odyssee.world");
    if (!read.world) {
        MESSAGE("carte absente : test sauté");
        return;
    }
    const world::Climate& climate = read.world->climate;
    const auto here = [](float x, float y) {
        return std::array{net::quantizePosition(x), net::quantizePosition(y)};
    };
    const auto capsule = here(1900, 2602);
    const auto gates = here(588, 610);
    const auto lair = here(3412, 1452);
    const auto village = here(3500, 2290);
    CHECK(climate.temperatureAt(capsule[0], capsule[1]) >= 15);
    CHECK(climate.gasAt(capsule[0], capsule[1]) == 0);
    CHECK(climate.temperatureAt(gates[0], gates[1]) <= -8);
    CHECK(climate.gasAt(lair[0], lair[1]) == 100);
    CHECK(climate.gasAt(village[0], village[1]) > 0);
    CHECK(climate.gasAt(village[0], village[1]) < server::kHarmfulGas); // le village se visite sans masque
}
