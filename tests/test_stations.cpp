// Postes posés par les joueurs : pose, reprise, artisanat à côté, coffres, repos, sauvegarde.
#include "GameWorld.hpp"
#include "persistence/SaveStore.hpp"

#include "odyssee/client/SnapshotObstacles.hpp"
#include "odyssee/net/Quantize.hpp"

#include <doctest/doctest.h>

#include <algorithm>
#include <array>
#include <cstdlib>
#include <filesystem>
#include <string>
#include <variant>
#include <vector>

using namespace odyssee;
using data::StationKind;
using net::StationOutcome;
using server::ConnectedPlayer;
using server::GameWorld;

namespace {

data::Catalog realCatalog() {
    auto result = data::Catalog::fromDirectory(std::string(ODYSSEE_SOURCE_DIR) + "/data");
    REQUIRE(result.catalog);
    return std::move(*result.catalog);
}

/// Un monde plat avec un ou deux joueurs, et de quoi jouer leurs gestes tick par tick.
struct Camp {
    GameWorld world;
    std::array<net::Tick, 2> ticks{1, 1};
    std::vector<net::GameEvent> events; ///< reçus par le joueur 0

    Camp() {
        world.useCatalog(realCatalog());
        world.syncPlayers(std::vector<ConnectedPlayer>{{0, 1, "Ana"}});
    }

    data::ItemId item(std::string_view key) const { return *world.catalog().findItem(key); }
    void give(std::string_view key, std::uint16_t count = 1) {
        REQUIRE(world.giveItem(0, item(key), count) == 0);
    }
    std::uint32_t owned(std::string_view key) const {
        return server::countItem(*world.inventoryOf(0), item(key));
    }

    void play(int count, std::uint16_t buttons, float yaw = 0.0f, std::int8_t forward = 0,
              std::uint8_t slot = 0) {
        net::InputCommand command;
        command.buttons = buttons;
        command.yaw = net::quantizeYaw(yaw);
        command.moveForward = forward;
        command.heldSlot = slot;
        for (int i = 0; i < count; ++i) {
            world.receiveInputs(0, net::InputBatch{ticks[0]++, {command}});
            world.step();
            for (auto& event : world.takeEvents(0)) {
                events.push_back(std::move(event));
            }
        }
    }
    void click(float yaw = 0.0f, std::uint8_t slot = 0) {
        play(1, static_cast<std::uint16_t>(net::InputButton::Secondary), yaw, 0, slot);
        play(1, 0, yaw, 0, slot);
    }
    void hold(int count, float yaw = 0.0f, std::uint8_t slot = 0) {
        play(count, static_cast<std::uint16_t>(net::InputButton::Secondary), yaw, 0, slot);
        play(1, 0, yaw, 0, slot);
    }

    /// Le dernier événement de ce type reçu par le joueur 0.
    template <typename Event> const Event* last() const {
        for (auto it = events.rbegin(); it != events.rend(); ++it) {
            if (const auto* event = std::get_if<Event>(&*it)) {
                return event;
            }
        }
        return nullptr;
    }
    StationOutcome outcome() const {
        const auto* notice = last<net::StationNotice>();
        REQUIRE(notice);
        return notice->outcome;
    }
    net::EntityId stationId() const {
        for (const auto& entity : world.snapshotFor(0, 1).entities) {
            if (entity.kind == net::EntityKind::Station) {
                return entity.id;
            }
        }
        return 0;
    }
    void craft(std::string_view key) {
        const auto recipes = world.catalog().recipes();
        const auto recipe = std::ranges::find(recipes, key, &data::RecipeDef::key);
        world.receiveRequest(
            0, net::CraftRequest{static_cast<std::uint16_t>(recipe - recipes.begin())});
        play(1, 0);
    }
};

} // namespace

TEST_CASE("Postes : chaque poste de items.txt se pose, et inversement") {
    const auto catalog = realCatalog();
    for (const data::ItemDef& item : catalog.items()) {
        CHECK(data::stationKindOf(item.key).has_value() ==
              (item.category == data::ItemCategory::Station));
    }
    for (std::uint8_t value = 1; data::stationKindFrom(value); ++value) {
        const StationKind kind = *data::stationKindFrom(value);
        CHECK(catalog.findItem(data::stationItemKey(kind)));
        CHECK(data::stationKindOf(data::stationItemKey(kind)) == kind);
    }
    CHECK_FALSE(data::stationKindFrom(0));
    CHECK_FALSE(data::stationKindFrom(200));
}

TEST_CASE("Postes : un clic droit pose le poste tenu devant soi, une seule fois") {
    Camp camp;
    camp.give("workbench");
    camp.hold(40); // bouton gardé : ni reposé, ni repris
    CHECK(camp.outcome() == StationOutcome::Placed);
    CHECK(camp.owned("workbench") == 0);
    const auto placed = camp.world.placedStations();
    REQUIRE(placed.size() == 1);
    CHECK(placed[0].kind == StationKind::Workbench);
    const auto feet = camp.world.motionOf(0)->position;
    CHECK(placed[0].position[0] - feet[0] == 205 + 126); // vers l'est, bord à 80 cm
    CHECK(placed[0].position[1] == feet[1]);
    CHECK(placed[0].yaw == net::quantizeYaw(180.0f)); // tourné vers le joueur
}

TEST_CASE("Postes : pas l'un sur l'autre, ni sur quelqu'un") {
    Camp camp;
    camp.give("chest");
    camp.give("campfire");
    camp.click(0.0f, 0);
    camp.click(0.0f, 1);
    CHECK(camp.outcome() == StationOutcome::NoSpot);
    CHECK(camp.owned("campfire") == 1);
    camp.click(90.0f, 1); // à côté : oui
    CHECK(camp.outcome() == StationOutcome::Placed);

    Camp crowded; // les joueurs apparaissent à 2 m l'un de l'autre, d'ouest en est
    crowded.world.syncPlayers(std::vector<ConnectedPlayer>{{0, 1, "Ana"}, {1, 2, "Teo"}});
    crowded.give("workbench");
    crowded.click(0.0f);
    CHECK(crowded.outcome() == StationOutcome::NoSpot);
}

TEST_CASE("Postes : clic droit tenu une seconde, on reprend le poste") {
    Camp camp;
    camp.give("workbench");
    camp.click();
    camp.hold(15);
    CHECK(camp.world.placedStations().size() == 1); // trop court
    camp.hold(20, 180.0f);
    CHECK(camp.world.placedStations().size() == 1); // dos tourné
    camp.hold(20);
    CHECK(camp.outcome() == StationOutcome::PickedUp);
    CHECK(camp.world.placedStations().empty());
    CHECK(camp.owned("workbench") == 1);
}

TEST_CASE("Postes : les recettes d'établi et de forge demandent le bon poste à côté") {
    Camp camp;
    camp.give("workbench");
    camp.give("wood_log", 4);
    camp.craft("plank");
    CHECK(camp.last<net::CraftStatus>()->outcome == net::CraftOutcome::NeedStation);
    camp.click();
    camp.craft("ingot");
    CHECK(camp.last<net::CraftStatus>()->outcome == net::CraftOutcome::NeedStation); // pas la forge
    camp.craft("plank");
    CHECK(camp.last<net::CraftStatus>()->outcome == net::CraftOutcome::Started);
    camp.play(40, 0);
    CHECK(camp.owned("plank") == 3);
    camp.play(60, 0, 180.0f, 127); // on s'éloigne
    camp.craft("plank");
    CHECK(camp.last<net::CraftStatus>()->outcome == net::CraftOutcome::NeedStation);
}

TEST_CASE("Artisanat : les voisins voient le geste, pas celui qui fabrique ni les absents") {
    Camp camp;
    camp.world.syncPlayers(std::vector<ConnectedPlayer>{{0, 1, "Ana"}, {1, 2, "Teo"}});
    camp.give("wood_log", 2);
    (void)camp.world.takeEvents(1);
    camp.craft("stick");
    CHECK_FALSE(camp.last<net::PlayerCrafting>());
    const auto seen = camp.world.takeEvents(1);
    const auto geste = std::ranges::find_if(seen, [](const net::GameEvent& event) {
        return std::holds_alternative<net::PlayerCrafting>(event);
    });
    REQUIRE(geste != seen.end());
    CHECK(std::get<net::PlayerCrafting>(*geste) == net::PlayerCrafting{0, 0, 40});
}

TEST_CASE("Postes : toute la chaîne, de l'établi à la hache de métal") {
    Camp camp;
    for (const auto& [key, count] : {std::pair{"wood_log", 20}, {"stone", 40}, {"ore", 12},
                                     {"stick", 2}, {"rope", 2}}) {
        camp.give(key, static_cast<std::uint16_t>(count));
    }
    const auto make = [&](std::string_view key) {
        camp.craft(key);
        REQUIRE_MESSAGE(camp.last<net::CraftStatus>()->outcome == net::CraftOutcome::Started, key);
        camp.play(400, 0);
        CHECK(camp.owned(key) > 0);
    };
    const auto put = [&](std::string_view key, float yaw) {
        const auto& slots = camp.world.inventoryOf(0)->slots;
        std::size_t slot = 0;
        while (slots[slot].count == 0 || slots[slot].item != camp.item(key).value) {
            ++slot;
        }
        camp.world.receiveRequest(
            0, net::MoveItem{static_cast<std::uint8_t>(slot), std::uint8_t{4}});
        camp.click(yaw, 4);
        REQUIRE(camp.outcome() == StationOutcome::Placed);
    };
    make("workbench");
    put("workbench", 0.0f);
    make("plank");
    make("plank");
    make("forge");
    put("forge", 180.0f);
    camp.give("wood_log", 20);
    make("ingot");
    make("ingot");
    make("metal_axe");
    CHECK(camp.owned("metal_axe") == 1);
}

TEST_CASE("Coffre : on y range, tous le voient, plein il ne se reprend pas, loin il se ferme") {
    Camp camp;
    camp.give("chest");
    camp.give("stone", 30);
    camp.click();
    const net::EntityId id = camp.stationId();
    REQUIRE(id != 0);
    camp.world.receiveRequest(0, net::MoveChestItem{1, 25});
    CHECK(camp.owned("stone") == 30); // pas ouvert : rien ne bouge

    camp.world.receiveRequest(0, net::UseStation{id});
    camp.play(1, 0);
    REQUIRE(camp.last<net::ChestContents>());
    CHECK(camp.last<net::ChestContents>()->slots.size() == 15);
    camp.world.receiveRequest(0, net::MoveChestItem{1, 25});
    camp.world.receiveRequest(0, net::MoveChestItem{1, 40}); // au-delà du coffre
    camp.play(1, 0);
    CHECK(camp.owned("stone") == 0);
    CHECK(camp.last<net::ChestContents>()->slots[0].count == 30);

    camp.hold(20);
    CHECK(camp.outcome() == StationOutcome::NotEmpty);
    CHECK(camp.world.placedStations().size() == 1);

    camp.play(60, 0, 180.0f, 127);
    CHECK(camp.last<net::ChestContents>()->station == 0); // refermé
    camp.world.receiveRequest(0, net::MoveChestItem{25, 1});
    CHECK(camp.owned("stone") == 0);
}

TEST_CASE("Sac de couchage : on réapparaît là où on a dormi, tant qu'il est là") {
    Camp camp;
    camp.give("sleeping_bag");
    camp.play(100, 0, 0.0f, 127);
    camp.click();
    camp.world.receiveRequest(0, net::UseStation{camp.stationId()});
    camp.play(1, 0);
    CHECK(camp.outcome() == StationOutcome::RestSet);
    const auto slept = camp.world.motionOf(0)->position;

    const auto die = [&] {
        camp.play(40, 0, 180.0f, 127);
        camp.world.setVitals(0, {0, 50'000, 50'000});
        camp.play(1, 0);
        return camp.world.motionOf(0)->position;
    };
    CHECK(die() == slept);
    camp.hold(20);
    CHECK(camp.outcome() == StationOutcome::PickedUp);
    CHECK(die()[0] < slept[0] - 1000); // retour à l'abri
}

TEST_CASE("Postes : la prédiction du client bute sur les mêmes volumes") {
    Camp camp;
    camp.give("forge");
    camp.click(37.0f);
    std::vector<sim::Obstacle> expected;
    data::appendStationObstacles(camp.world.placedStations().at(0), expected);
    CHECK(expected.size() == 2);
    const auto types = data::ResourceCatalog::fromDirectory(std::string(ODYSSEE_SOURCE_DIR) + "/data",
                                                            camp.world.catalog());
    REQUIRE(types.catalog);
    CHECK(client::snapshotObstacles(camp.world.snapshotFor(0, 1), *types.catalog) == expected);

    const auto before = camp.world.motionOf(0)->position;
    camp.play(60, 0, 37.0f, 127);
    const auto after = camp.world.motionOf(0)->position;
    CHECK(std::abs(after[0] - before[0]) < 256); // arrêté par la forge
}

TEST_CASE("Postes : pas de place sur une pente, contre un mur ou au-dessus du vide") {
    class Slope final : public sim::Terrain {
      public:
        std::int32_t groundHeight(std::int32_t x, std::int32_t) const override { return x; }
    };
    class Wall final : public sim::Terrain {
      public:
        std::int32_t groundHeight(std::int32_t, std::int32_t) const override { return 0; }
        bool isSolid(std::int32_t x, std::int32_t, std::int32_t, std::int32_t) const override {
            return x > 400;
        }
    };
    const auto fits = [](const sim::Terrain& terrain) {
        return data::stationSpotBefore(terrain, {0, 0, 0}, 0, StationKind::Workbench, {}).fits;
    };
    CHECK_FALSE(fits(Slope{}));
    CHECK_FALSE(fits(Wall{}));
    CHECK_FALSE(fits(sim::FlatTerrain{-1000}));
    CHECK(fits(sim::FlatTerrain{0}));
}

TEST_CASE("Postes : sauvegardés avec le contenu des coffres ; la table de l'abri, non") {
    Camp camp;
    camp.world.addShelterMapTable();
    camp.give("chest");
    camp.give("stone", 12);
    camp.click(180.0f);
    const auto placed = camp.world.placedStations();
    REQUIRE(placed.size() == 2);
    for (net::EntityId id = net::kFirstStationEntity; id < net::kFirstStationEntity + 2; ++id) {
        camp.world.receiveRequest(0, net::UseStation{id});
        camp.world.receiveRequest(0, net::MoveChestItem{1, 27});
    }
    CHECK(camp.owned("stone") == 0);

    const auto path =
        (std::filesystem::temp_directory_path() / "odyssee_test_postes.sqlite").string();
    std::filesystem::remove(path);
    std::optional<server::WorldSave> save;
    {
        auto store = server::SaveStore::open(path);
        REQUIRE(store);
        REQUIRE(store->store(camp.world.save()));
        save = store->load();
    }
    std::filesystem::remove(path);
    REQUIRE(save);
    CHECK(*save == camp.world.save());
    REQUIRE(save->stations.size() == 1);

    GameWorld after;
    after.useCatalog(realCatalog());
    after.addShelterMapTable();
    after.load(*save);
    CHECK(after.placedStations() == placed);
    CHECK(after.save().stations == save->stations);
    CHECK(after.save().stations[0].slots[2].count == 12);
}

TEST_CASE("Postes : au plus 256 dans le monde") {
    server::ecs::Registry registry;
    server::StationField field;
    const data::PlacedStation where{StationKind::Campfire, {0, 0, 0}, 0};
    for (std::size_t i = 0; i < server::StationField::kMaxStations; ++i) {
        REQUIRE(field.place(registry, where));
    }
    CHECK_FALSE(field.place(registry, where));
    field.remove(registry, field.stations()[10]);
    CHECK(field.place(registry, where)); // un numéro s'est libéré
}
