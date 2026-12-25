// La trame principale (docs/ZONES.md) : morceaux de clé laissés par les boss, Grande Clé refondue, mécanismes, sauvegarde.
#include "GameWorld.hpp"
#include "persistence/SaveStore.hpp"

#include "odyssee/quest/Barriers.hpp"

#include <doctest/doctest.h>

#include <algorithm>
#include <cstdio>
#include <string>
#include <variant>
#include <vector>

using namespace odyssee;
using quest::Milestone;
using server::ConnectedPlayer;
using server::GameWorld;

namespace {

const std::vector<ConnectedPlayer> kAna{{0, 1, "Ana"}};
const std::vector<ConnectedPlayer> kBoth{{0, 1, "Ana"}, {1, 1, "Tom"}};

GameWorld furnishedWorld() {
    GameWorld world;
    auto read = data::Catalog::fromDirectory(std::string(ODYSSEE_SOURCE_DIR) + "/data");
    REQUIRE(read.catalog);
    world.useCatalog(std::move(*read.catalog));
    return world;
}

/// Ses pieds, puis `meters` vers l'est.
std::array<std::int32_t, 3> besideAna(const GameWorld& world, int meters) {
    auto at = world.motionOf(0)->position;
    at[0] += meters * 256;
    return at;
}

std::uint8_t rankOf(std::string_view id) {
    return *quest::mechanismOf(id);
}

template <typename Event> std::vector<Event> eventsOf(GameWorld& world, net::PlayerId player) {
    std::vector<Event> found;
    for (const net::GameEvent& event : world.takeEvents(player)) {
        if (const auto* wanted = std::get_if<Event>(&event)) {
            found.push_back(*wanted);
        }
    }
    return found;
}

/// Un monde où ces étapes sont franchies et où le fourgon a laissé son morceau à `meters` d'Ana.
GameWorld worldWith(std::vector<std::string> milestones, int meters = 1) {
    GameWorld world = furnishedWorld();
    world.syncPlayers(kAna);
    server::WorldSave save = world.save();
    save.milestones = std::move(milestones);
    save.relics = {{"gardien_recrutement", besideAna(world, meters)}};
    GameWorld later = furnishedWorld();
    later.load(save);
    later.syncPlayers(kBoth);
    return later;
}

} // namespace

TEST_CASE("Trame : un morceau ramassé est à tout le groupe, une seule fois") {
    GameWorld world = worldWith({});
    const std::uint8_t shard = rankOf("gardien_recrutement");
    const auto greeted = eventsOf<net::RelicState>(world, 1); // en arrivant, on voit le morceau au sol
    REQUIRE(greeted.size() == 1);
    CHECK((greeted[0].lying && greeted[0].mechanism == shard));
    (void)world.takeEvents(0);

    world.receiveRequest(0, net::UseMechanism{shard});
    CHECK(world.quest().done().has(Milestone::CityShard));
    CHECK(world.quest().lyingRelics().empty());
    const auto told = eventsOf<net::QuestState>(world, 1);
    REQUIRE(told.size() == 1);
    CHECK(told[0] == net::QuestState{2, static_cast<std::uint8_t>(Milestone::CityShard), 0});

    world.receiveRequest(1, net::UseMechanism{shard}); // il n'y en a qu'un
    CHECK(eventsOf<net::QuestState>(world, 1).empty());
}

TEST_CASE("Trame : trop loin, on ne ramasse rien") {
    GameWorld world = worldWith({}, 6);
    world.receiveRequest(0, net::UseMechanism{rankOf("gardien_recrutement")});
    CHECK_FALSE(world.quest().done().has(Milestone::CityShard));
}

TEST_CASE("Trame : la Grande Clé demande les trois morceaux, et ne va dans aucun sac") {
    const auto recipeOf = [](const GameWorld& world) {
        const auto recipes = world.catalog().recipes();
        return static_cast<std::uint16_t>(std::ranges::find(recipes, "gate_key", &data::RecipeDef::key) - recipes.begin());
    };
    for (const bool complete : {false, true}) {
        CAPTURE(complete);
        GameWorld world = worldWith(complete ? std::vector<std::string>{"city_shard", "marsh_shard", "snow_shard"}
                                             : std::vector<std::string>{"city_shard", "marsh_shard"});
        const data::RecipeDef& recipe = world.catalog().recipes()[recipeOf(world)];
        REQUIRE(recipe.milestone == Milestone::GateKey);
        for (const data::ItemStack& input : recipe.inputs) {
            world.giveItem(0, input.item, input.count);
        }
        server::WorldSave save = world.save(); // une forge à côté d'elle
        save.stations = {{data::PlacedStation{data::StationKind::Forge, besideAna(world, 2), 0}, {}}};
        GameWorld smithy = furnishedWorld();
        smithy.load(save);
        smithy.syncPlayers(kAna);

        smithy.receiveRequest(0, net::CraftRequest{recipeOf(smithy)});
        for (std::uint32_t tick = 0; tick <= recipe.ticks; ++tick) {
            smithy.step();
        }
        CHECK(smithy.quest().done().has(Milestone::GateKey) == complete);
        CHECK(server::countItem(*smithy.inventoryOf(0), recipe.output.item) == 0);
        CHECK((server::countItem(*smithy.inventoryOf(0), recipe.inputs[0].item) == 0) == complete); // refusée : rien n'est pris
    }
}

TEST_CASE("Trame : un mécanisme refuse tant qu'il manque quelque chose") {
    server::QuestLog log;
    const std::array<std::int32_t, 3> gate{1000, 2000, 300};
    const world::Marker marker{world::MarkerKind::Mechanism, gate, 0, "grande_porte_socle"};
    log.setPlaces({&marker, 1});
    const std::uint8_t rank = rankOf("grande_porte_socle");
    CHECK_FALSE(log.use(rank, gate));
    log.restore({Milestone::GateKey});
    CHECK(log.use(rank, gate) == Milestone::GateOpen);
    CHECK_FALSE(log.use(rank, gate)); // déjà ouverte
    CHECK_FALSE(log.use(rankOf("bunker_levier"), gate)); // pas sur cette carte
}

TEST_CASE("Trame : un boss dont on a le morceau n'en laisse plus") {
    server::QuestLog log;
    CHECK(log.dropRelic("mere_des_marais", {}));
    CHECK_FALSE(log.dropRelic("decontamineur", {})); // un mini-boss n'en a pas
    log.restore({Milestone::MarshShard});
    CHECK_FALSE(log.dropRelic("mere_des_marais", {}));
}

TEST_CASE("Trame : étapes et morceaux au sol passent par la base") {
    const std::string path = "/tmp/odyssee_test_trame.sqlite";
    std::remove(path.c_str());
    server::WorldSave save;
    save.milestones = {"shelter_power", "marsh_shard"};
    save.relics = {{"sentinelle_portes", {1, -2, 3}}};
    {
        auto store = server::SaveStore::open(path);
        REQUIRE(store);
        CHECK(store->store(save));
    }
    auto again = server::SaveStore::open(path);
    REQUIRE(again);
    CHECK(again->load() == save);
    std::remove(path.c_str());
}

namespace {

world::Marker mechanismAtFeet(const GameWorld& world, std::string id, int meters, std::uint16_t yaw = 0) {
    return {world::MarkerKind::Mechanism, besideAna(world, meters), yaw, std::move(id)};
}

void give(server::WorldSave& save, const GameWorld& world, std::string_view item, std::uint16_t count) {
    const auto id = world.catalog().findItem(item);
    REQUIRE(id);
    for (net::InventorySlot& slot : save.players.at(0).inventory) {
        if (slot.count == 0) {
            slot = {id->value, count};
            return;
        }
    }
}

} // namespace

TEST_CASE("Trame : réparer le groupe de secours prend une corde et quatre bûches") {
    GameWorld world = furnishedWorld();
    world.syncPlayers(kAna);
    const std::vector places{mechanismAtFeet(world, "abri_disjoncteur", 1)};
    world.setMechanisms(places);
    const net::UseMechanism repair{rankOf("abri_disjoncteur")};
    world.receiveRequest(0, repair);
    CHECK_FALSE(world.quest().done().has(Milestone::ShelterPower)); // rien dans le sac

    server::WorldSave save = world.save();
    give(save, world, "rope", 1);
    give(save, world, "wood_log", 6);
    GameWorld later = furnishedWorld();
    later.setMechanisms(places);
    later.load(save);
    later.syncPlayers(kAna);
    later.receiveRequest(0, repair);
    CHECK(later.quest().done().has(Milestone::ShelterPower));
    const auto* bag = later.inventoryOf(0);
    REQUIRE(bag);
    CHECK(server::countItem(*bag, *later.catalog().findItem("rope")) == 0);
    CHECK(server::countItem(*bag, *later.catalog().findItem("wood_log")) == 2);
}

TEST_CASE("Trame : le wagon emmène ceux qui sont dedans, et eux seuls") {
    GameWorld world = furnishedWorld();
    world.syncPlayers(kAna);
    server::WorldSave save = world.save();
    save.milestones = {"gate_open"};
    GameWorld later = furnishedWorld();
    later.load(save);
    later.syncPlayers(kAna);
    const std::vector places{mechanismAtFeet(later, "wagon_quai", 1), mechanismAtFeet(later, "wagon_coeur", 101, 16384)};
    later.setMechanisms(places);
    const auto before = later.motionOf(0)->position;
    later.receiveRequest(0, net::UseMechanism{rankOf("wagon_quai")});
    CHECK(eventsOf<net::RideStarted>(later, 0).size() == 1);
    for (std::uint32_t tick = 0; tick < quest::kRideTicks; ++tick) {
        CHECK(later.motionOf(0)->position[0] == before[0]);
        later.step();
    }
    const auto after = later.motionOf(0)->position; // à 1 m à l'ouest du marqueur ; l'autre wagon est tourné d'un quart
    CHECK(after[0] == doctest::Approx(before[0] + 101 * 256).epsilon(0.001));
    CHECK(after[1] == doctest::Approx(before[1] - 256).epsilon(0.001));
}

TEST_CASE("Trame : une barrière arrête jusqu'à ce que son étape soit franchie") {
    const auto end = [](std::int32_t y) { return world::Marker{world::MarkerKind::Barrier, {1000, y, 0}, 0, "grande_porte"}; };
    const std::vector ends{end(-2000), end(2000)};
    const auto closed = quest::closedBarriers(ends, {});
    REQUIRE(closed.size() == 1);
    CHECK(closed[0].touches(1000, 0, 90));
    CHECK(closed[0].touches(1000 + 200, 1900, 90));
    CHECK_FALSE(closed[0].touches(1000 + 230, 0, 90)); // 128 d'épaisseur, 90 de rayon
    CHECK_FALSE(closed[0].touches(1000, 2300, 90));    // passé le bout
    CHECK(quest::closedBarriers(ends, {Milestone::GateOpen}).empty());
}

TEST_CASE("Trame : une longue muraille en biais ne laisse passer nulle part") {
    const sim::Barrier wall{{0, 0}, {900 * 256, 700 * 256}, 256, 0, 1000};
    for (int k = 0; k <= 100; ++k) {
        const std::int32_t x = 9 * 256 * k;
        const std::int32_t y = 7 * 256 * k;
        CHECK(wall.touches(x, y, 0));
        CHECK_FALSE(wall.touches(x + 300, y - 300, 90)); // 1,65 m à côté
    }
}

TEST_CASE("Trame : un bunker s'ouvre à tout le groupe avec son code, et avec lui seulement") {
    GameWorld world = worldWith({});
    const std::uint8_t vault = rankOf("butte_02");
    const std::uint16_t code = quest::mechanismAt(vault)->code;
    const std::vector<world::Marker> keypad{{world::MarkerKind::Mechanism, besideAna(world, 1), 0, "butte_02"}};
    world.setMechanisms(keypad);
    (void)world.takeEvents(0);
    (void)world.takeEvents(1);

    world.receiveRequest(0, net::UseMechanism{vault}); // sans code, rien
    CHECK(world.takeEvents(0).empty());
    world.receiveRequest(0, net::EnterCode{vault, static_cast<std::uint16_t>(code + 1)});
    CHECK(eventsOf<net::CodeRefused>(world, 0).size() == 1);
    CHECK_FALSE(world.quest().done().has(Milestone::VaultCity));

    world.receiveRequest(0, net::EnterCode{vault, code});
    CHECK(world.quest().done().has(Milestone::VaultCity));
    CHECK(eventsOf<net::QuestState>(world, 1).size() == 1);
    CHECK(eventsOf<net::CodeRefused>(world, 0).empty());
}
