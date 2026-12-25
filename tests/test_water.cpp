// Boire et cuire (T099) : puiser, purifier au feu, manger cru ; ce qui ne tient pas tombe au sol.
#include "GameWorld.hpp"
#include "ItemUse.hpp"

#include "odyssee/data/Catalog.hpp"
#include "odyssee/sim/Water.hpp"

#include <doctest/doctest.h>

#include <algorithm>
#include <memory>
#include <string>
#include <vector>

using namespace odyssee;
using server::ConnectedPlayer;
using server::GameWorld;

namespace {

/// Une rive : le sol est à 50 cm au-dessus de l'eau à l'ouest de x = 0, un mètre sous elle à l'est.
class Bank final : public sim::Terrain {
  public:
    [[nodiscard]] std::int32_t groundHeight(std::int32_t x, std::int32_t) const override {
        return x < 0 ? 128 : -256;
    }
};

/// Un pont au-dessus de l'eau : le relief est noyé, mais on marche plus haut.
class Bridge final : public sim::Terrain {
  public:
    [[nodiscard]] std::int32_t groundHeight(std::int32_t, std::int32_t) const override {
        return -512;
    }
    [[nodiscard]] std::int32_t groundBelow(std::int32_t, std::int32_t,
                                           std::int32_t) const override {
        return 256;
    }
};

data::Catalog realCatalog() {
    auto result = data::Catalog::fromDirectory(std::string(ODYSSEE_SOURCE_DIR) + "/data");
    REQUIRE(result.catalog);
    return std::move(*result.catalog);
}

/// Un joueur sur la rive, à 1 m de l'eau, tourné vers elle (cap 0 : est).
struct Shore {
    GameWorld world;
    net::Tick tick = 1;

    explicit Shore(std::int32_t x = -256) : world(std::make_unique<Bank>(), spawnAt(x)) {
        world.useCatalog(realCatalog());
        world.syncPlayers(std::vector<ConnectedPlayer>{{0, 1, "Ana"}});
    }

    /// Le joueur 0 apparaît 1,5 écart à l'ouest du point : on vise sa place, pas le point.
    static server::SpawnPoint spawnAt(std::int32_t x) {
        GameWorld probe(std::make_unique<Bank>(), server::SpawnPoint{{0, 0, 128}, 0});
        probe.syncPlayers(std::vector<ConnectedPlayer>{{0, 1, "Ana"}});
        return {{x - probe.motionOf(0)->position[0], 0, 128}, 0};
    }

    data::ItemId item(std::string_view key) const { return *world.catalog().findItem(key); }
    std::uint32_t owned(std::string_view key) const {
        return server::countItem(*world.inventoryOf(0), item(key));
    }
    void press(std::uint16_t buttons) {
        for (const std::uint16_t pressed : {buttons, std::uint16_t{0}}) {
            net::InputCommand command;
            command.buttons = pressed;
            world.receiveInputs(0, net::InputBatch{tick++, {command}});
            world.step();
        }
    }
    void use() { press(static_cast<std::uint16_t>(net::InputButton::Use)); }
    void thirsty() {
        world.setVitals(0, server::Vitals{server::VitalsTuning::kVitalScale, 50'000, 20'000});
    }
};

} // namespace

TEST_CASE("Eau : à portée depuis la rive, pas de dos, ni de loin, ni d'un pont") {
    const Bank bank;
    CHECK(sim::isWaterAhead(bank, {-256, 0, 128}, 0));
    CHECK(sim::isWaterAhead(bank, {512, 0, -256}, 0)); // dedans
    CHECK_FALSE(sim::isWaterAhead(bank, {-256, 0, 128}, 32768));
    CHECK_FALSE(sim::isWaterAhead(bank, {-1024, 0, 128}, 0));
    CHECK_FALSE(sim::isWaterAhead(bank, {-256, 0, 1024}, 0)); // du haut d'une falaise
    CHECK_FALSE(sim::isWaterAhead(Bridge{}, {0, 0, 256}, 0));
    CHECK_FALSE(sim::isWaterAhead(sim::FlatTerrain{sim::kNoGround}, {0, 0, 0}, 0)); // un trou
}

TEST_CASE("Eau : mains vides, on boit une gorgée, un peu malade") {
    Shore shore;
    shore.thirsty();
    shore.use();
    const auto vitals = *shore.world.vitalsOf(0);
    CHECK(vitals.thirst > 29'000);
    CHECK(vitals.thirst < 30'000);
    CHECK(vitals.health == 97'000);

    Shore inland(-2560);
    inland.thirsty();
    inland.use();
    CHECK(inland.world.vitalsOf(0)->thirst < 20'000);
}

TEST_CASE("Gourde : remplie à la rive, sale ; bue, elle redevient vide") {
    Shore shore;
    REQUIRE(shore.world.giveItem(0, shore.item("canteen"), 1) == 0);
    shore.use();
    CHECK(shore.owned("canteen_dirty") == 1);
    CHECK(shore.owned("canteen") == 0);

    shore.thirsty();
    shore.use(); // pleine, au bord de l'eau : on la boit
    CHECK(shore.owned("canteen") == 1);
    CHECK(shore.world.vitalsOf(0)->thirst > 59'000);
    CHECK(shore.world.vitalsOf(0)->health == 88'000);
}

TEST_CASE("Gourde : le feu de camp purifie l'eau, et il en faut un") {
    Shore shore(-2560);
    REQUIRE(shore.world.giveItem(0, shore.item("campfire"), 1) == 0);
    REQUIRE(shore.world.giveItem(0, shore.item("canteen_dirty"), 1) == 0);
    const auto& recipes = shore.world.catalog().recipes();
    const auto boil = std::ranges::find(recipes, "canteen_clean", &data::RecipeDef::key);
    REQUIRE(boil != recipes.end());
    const net::CraftRequest request{static_cast<std::uint16_t>(boil - recipes.begin())};

    shore.world.receiveRequest(0, request);
    CHECK(shore.owned("canteen_dirty") == 1); // pas de feu : rien ne commence
    shore.press(static_cast<std::uint16_t>(net::InputButton::Secondary));
    REQUIRE(shore.owned("campfire") == 0);
    shore.world.receiveRequest(0, request);
    CHECK(shore.owned("canteen_dirty") == 0);
    for (std::uint32_t i = 0; i < boil->ticks; ++i) {
        shore.world.step();
    }
    CHECK(shore.owned("canteen_clean") == 1);
}

TEST_CASE("Cru ou sale : rend malade sans tuer ; cuit nourrit mieux") {
    const data::Catalog catalog = realCatalog();
    server::Inventory inventory;
    REQUIRE(server::addItem(inventory, *catalog.findItem("venison"), 1, catalog) == 0);
    server::Vitals weak{3'000, 0, 0};
    REQUIRE(server::useItem(inventory, 0, weak, catalog));
    CHECK(weak.health == server::kUnitsPerHealthPoint);

    const auto* raw = catalog.item(*catalog.findItem("venison"));
    const auto* cooked = catalog.item(*catalog.findItem("cooked_venison"));
    CHECK(cooked->eat > raw->eat);
    CHECK(cooked->hurt == 0);
}

TEST_CASE("Arrivée : la gourde de départ une seule fois") {
    GameWorld world;
    world.useCatalog(realCatalog());
    world.setStartingItems({"canteen"});
    const auto canteen = *world.catalog().findItem("canteen");
    world.syncPlayers(std::vector<ConnectedPlayer>{{0, 1, "Ana"}});
    CHECK(server::countItem(*world.inventoryOf(0), canteen) == 1);
    world.syncPlayers({});
    world.syncPlayers(std::vector<ConnectedPlayer>{{0, 2, "Ana"}});
    CHECK(server::countItem(*world.inventoryOf(0), canteen) == 1);
}

TEST_CASE("Sac plein : le résultat d'une fabrication reste au sol") {
    Shore shore(-2560);
    const auto stone = shore.item("stone");
    const auto stack = shore.world.catalog().item(stone)->maxStack;
    REQUIRE(shore.world.giveItem(0, shore.item("wood_log"), 2) == 0);
    for (std::size_t i = 1; i < net::kInventorySlots; ++i) {
        REQUIRE(shore.world.giveItem(0, stone, stack) == 0);
    }
    shore.world.receiveRequest(0, net::CraftRequest{0}); // bâton : une bûche reste dans sa case
    for (int i = 0; i < 41; ++i) {
        shore.world.step();
    }
    CHECK(shore.owned("stick") == 0);
    REQUIRE(shore.world.bags().size() == 1);
    const auto bag = shore.world.bagContents(net::kFirstBagEntity);
    REQUIRE(bag);
    CHECK(bag->slots[0] == net::InventorySlot{shore.item("stick").value, 4});
}
