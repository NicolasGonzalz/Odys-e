// Le ciel : l'heure, la météo, et la nuit qu'on passe en dormant.
#include "GameWorld.hpp"
#include "sky/Sky.hpp"

#include <doctest/doctest.h>

#include <set>
#include <string>
#include <variant>
#include <vector>

using namespace odyssee;
using server::ConnectedPlayer;
using server::GameWorld;
using server::Sky;

namespace {

Sky at(std::uint32_t hour, net::Weather weather = net::Weather::Clear) {
    return Sky{{hour * sim::kTicksPerHour, 3}, weather, 100'000};
}

template <typename Event> std::vector<Event> only(const std::vector<net::GameEvent>& events) {
    std::vector<Event> found;
    for (const net::GameEvent& event : events) {
        if (const auto* wanted = std::get_if<Event>(&event)) {
            found.push_back(*wanted);
        }
    }
    return found;
}

/// Deux joueurs, chacun son sac de couchage posé devant lui.
struct Bivouac {
    GameWorld world;

    Bivouac() {
        auto read = data::Catalog::fromDirectory(std::string(ODYSSEE_SOURCE_DIR) + "/data");
        world.useCatalog(std::move(*read.catalog));
        world.syncPlayers(std::vector<ConnectedPlayer>{{0, 1, "Ana"}, {1, 2, "Bilal"}});
        for (const net::PlayerId id : {net::PlayerId{0}, net::PlayerId{1}}) {
            CHECK(world.giveItem(id, *world.catalog().findItem("sleeping_bag"), 1) == 0);
            press(id, net::InputButton::Secondary);
        }
    }
    void press(net::PlayerId id, net::InputButton button) {
        net::InputCommand command;
        command.buttons = static_cast<std::uint16_t>(button);
        world.receiveInputs(id, net::InputBatch{++ticks[id], {command}});
        world.step();
        world.receiveInputs(id, net::InputBatch{++ticks[id], {net::InputCommand{}}});
        world.step();
    }
    net::StationOutcome lieDown(net::PlayerId id) {
        for (const auto& entity : world.snapshotFor(id, 1).entities) {
            if (entity.kind == net::EntityKind::Station) {
                (void)world.takeEvents(id);
                world.receiveRequest(id, net::UseStation{entity.id});
                const auto notices = only<net::StationNotice>(world.takeEvents(id));
                if (!notices.empty()) {
                    return notices.back().outcome;
                }
            }
        }
        FAIL("aucun sac de couchage à portée");
        return net::StationOutcome::NoSpot;
    }

    std::array<net::Tick, 2> ticks{};
};

} // namespace

TEST_CASE("Ciel : une journée fait 24 heures, puis c'est le lendemain") {
    sim::DayClock clock{sim::kTicksPerDay - 1, 1};
    clock = sim::next(clock);
    CHECK(clock == sim::DayClock{0, 2});
    CHECK(clock.isNight());
    CHECK_FALSE(sim::DayClock{12 * sim::kTicksPerHour, 1}.isNight());
    CHECK(sim::nextDawn({22 * sim::kTicksPerHour, 5}) == sim::DayClock{6 * sim::kTicksPerHour, 6});
    CHECK(sim::nextDawn({3 * sim::kTicksPerHour, 5}) == sim::DayClock{6 * sim::kTicksPerHour, 5});
}

TEST_CASE("Ciel : la météo change toute seule, passe par tous les temps, et se rejoue à l'identique") {
    Sky sky;
    Sky twin;
    std::set<net::Weather> seen;
    for (std::uint32_t tick = 0; tick < 20 * sim::kTicksPerDay; ++tick) {
        sky = server::stepSky(sky);
        twin = server::stepSky(twin);
        seen.insert(sky.weather);
    }
    CHECK(seen.size() == net::kWeatherCount);
    CHECK(sky == twin);
    CHECK(sky.clock.day == 21);
}

TEST_CASE("Ciel : il fait plus froid la nuit et sous l'orage ; un toit en protège") {
    CHECK(server::skyWarmth(at(13), false) == 3);
    CHECK(server::skyWarmth(at(1), false) == -9);
    const std::int32_t outside = server::skyWarmth(at(13, net::Weather::Storm), false);
    CHECK(outside < server::skyWarmth(at(13, net::Weather::Rain), false));
    CHECK(outside < server::skyWarmth(at(13, net::Weather::Storm), true));
}

TEST_CASE("Ciel : chacun apprend l'heure en arrivant, puis à chaque changement de temps") {
    GameWorld world;
    world.setSky({{500, 2}, net::Weather::Fog, 2});
    world.syncPlayers(std::vector<ConnectedPlayer>{{0, 1, "Ana"}});
    const auto greeting = only<net::WorldSky>(world.takeEvents(0));
    REQUIRE(greeting.size() == 1);
    CHECK(greeting[0] == net::WorldSky{500, 2, net::Weather::Fog, false});
    world.setSky({{500, 2}, net::Weather::Fog, 1});
    world.step();
    const bool changed = world.sky().weather != net::Weather::Fog;
    CHECK(only<net::WorldSky>(world.takeEvents(0)).size() == (changed ? 1 : 0));
    CHECK(world.sky().weatherTicksLeft > 1000);
}

TEST_CASE("Sommeil : la nuit passe quand tous les joueurs présents sont couchés") {
    Bivouac camp;
    camp.world.setSky(at(12));
    CHECK(camp.lieDown(0) == net::StationOutcome::RestSet); // de jour, on ne dort pas

    camp.world.setSky(at(23));
    CHECK(camp.lieDown(0) == net::StationOutcome::Waiting);
    CHECK(camp.world.sky().clock.isNight());
    (void)camp.world.takeEvents(1);
    CHECK(camp.lieDown(1) == net::StationOutcome::Slept);
    CHECK(camp.world.sky().clock == sim::DayClock{6 * sim::kTicksPerHour, 4});
    CHECK(camp.world.vitalsOf(0)->hunger < 85'000);
    CHECK(camp.world.vitalsOf(0)->hunger > 75'000);
}
