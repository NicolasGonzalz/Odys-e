// Le carnet de survie (T078) : les premières fois, une seule fois, et retrouvées à la reprise.
#include "GameWorld.hpp"

#include <doctest/doctest.h>

#include <algorithm>
#include <string>
#include <variant>
#include <vector>

using namespace odyssee;
using server::ConnectedPlayer;
using server::GameWorld;

namespace {

GameWorld furnishedWorld() {
    GameWorld world;
    auto read = data::Catalog::fromDirectory(std::string(ODYSSEE_SOURCE_DIR) + "/data");
    world.useCatalog(std::move(*read.catalog));
    return world;
}

std::vector<net::SurvivalNote> notesIn(const std::vector<net::GameEvent>& events) {
    std::vector<net::SurvivalNote> found;
    for (const net::GameEvent& event : events) {
        if (const auto* note = std::get_if<net::SurvivalNote>(&event)) {
            found.push_back(*note);
        }
    }
    return found;
}

void eatOnce(GameWorld& world, net::Tick& tick) {
    net::InputCommand command;
    command.buttons = static_cast<std::uint16_t>(net::InputButton::Use);
    world.receiveInputs(0, net::InputBatch{++tick, {command}});
    world.step();
    world.receiveInputs(0, net::InputBatch{++tick, {net::InputCommand{}}});
    world.step();
}

} // namespace

TEST_CASE("Carnet : une première fois s'écrit une fois, survit à une sauvegarde, et revient à la connexion") {
    GameWorld world = furnishedWorld();
    const std::vector<ConnectedPlayer> ana{{0, 1, "Ana"}};
    world.syncPlayers(ana);
    const data::ItemId berries = *world.catalog().findItem("berries");
    CHECK(world.giveItem(0, berries, 3) == 0);
    net::Tick tick = 0;
    eatOnce(world, tick);
    eatOnce(world, tick);
    const net::SurvivalNote eaten{net::NoteKind::Consumed, berries.value, true};
    CHECK(notesIn(world.takeEvents(0)) == std::vector{eaten});

    GameWorld later = furnishedWorld();
    later.load(world.save());
    later.syncPlayers(ana);
    const net::SurvivalNote remembered{net::NoteKind::Consumed, berries.value, false};
    CHECK(notesIn(later.takeEvents(0)) == std::vector{remembered});
    tick = 0;
    eatOnce(later, tick);
    CHECK(notesIn(later.takeEvents(0)).empty());
}
