// Les chargeurs des armes (T101) : on tire, on recharge, et changer d'objet interrompt.
#include "GameWorld.hpp"
#include "Magazines.hpp"

#include "odyssee/data/Catalog.hpp"

#include <doctest/doctest.h>

#include <string>
#include <vector>

using namespace odyssee;
using server::Magazines;
using server::ReloadStep;

namespace {

data::ItemDef gun(std::uint8_t magazine, std::uint16_t id = 7) {
    data::ItemDef item;
    item.id = data::ItemId{id};
    item.attack = data::kBareHands;
    item.attack->magazine = magazine;
    item.attack->reloadMs = 200; // 4 ticks
    return item;
}

/// Un joueur armé, dans un monde vide, avec les vraies données.
struct Range {
    server::GameWorld world;
    net::Tick tick = 1;
    std::uint32_t shots = 0;
    std::vector<net::WeaponReload> reloads;

    Range(std::string_view weapon, std::string_view ammo, std::uint16_t count) {
        auto loaded = data::Catalog::fromDirectory(std::string(ODYSSEE_SOURCE_DIR) + "/data");
        REQUIRE(loaded.catalog);
        world.useCatalog(std::move(*loaded.catalog));
        world.syncPlayers(std::vector<server::ConnectedPlayer>{{0, 1, "Ana"}});
        world.giveItem(0, *world.catalog().findItem(weapon), 1);
        world.giveItem(0, *world.catalog().findItem(ammo), count);
    }

    void hold(net::InputButton button, int ticks, std::uint8_t slot = 0) {
        for (int i = 0; i < ticks; ++i) {
            net::InputCommand input;
            input.buttons = static_cast<std::uint16_t>(button);
            input.heldSlot = slot;
            world.receiveInputs(0, net::InputBatch{tick++, {input}});
            world.step();
            for (const net::GameEvent& event : world.takeEvents(0)) {
                shots += std::holds_alternative<net::WeaponFired>(event) ? 1U : 0U;
                if (const auto* reload = std::get_if<net::WeaponReload>(&event)) {
                    reloads.push_back(*reload);
                }
            }
        }
    }
};

} // namespace

TEST_CASE("Chargeur : vide, il se recharge seul ; sinon il faut le demander") {
    const data::ItemDef pistol = gun(2);
    Magazines magazines;
    CHECK(stepReload(magazines, &pistol, true, 10) == ReloadStep::Idle); // déjà plein
    spendRound(magazines, pistol);
    CHECK(stepReload(magazines, &pistol, false, 10) == ReloadStep::Idle);
    spendRound(magazines, pistol);
    CHECK(isMagazineEmpty(magazines, pistol));
    CHECK(stepReload(magazines, &pistol, false, 0) == ReloadStep::Idle); // plus de munitions
    CHECK(stepReload(magazines, &pistol, false, 10) == ReloadStep::Started);
    for (int i = 0; i < 3; ++i) {
        CHECK(stepReload(magazines, &pistol, false, 10) == ReloadStep::Busy);
    }
    CHECK(stepReload(magazines, &pistol, false, 10) == ReloadStep::Done);
    CHECK_FALSE(isMagazineEmpty(magazines, pistol));
}

TEST_CASE("Chargeur : changer d'objet interrompt, et tout est à refaire") {
    const data::ItemDef pistol = gun(1);
    Magazines magazines;
    spendRound(magazines, pistol);
    CHECK(stepReload(magazines, &pistol, false, 5) == ReloadStep::Started);
    CHECK(stepReload(magazines, &pistol, false, 5) == ReloadStep::Busy);
    CHECK(stepReload(magazines, nullptr, false, 0) == ReloadStep::Idle);
    CHECK(isMagazineEmpty(magazines, pistol));
    CHECK(stepReload(magazines, &pistol, false, 5) == ReloadStep::Started);
    CHECK(magazines.ticksLeft == 4);
}

TEST_CASE("Chargeur : demander sans rien de plus à y mettre ne fait rien") {
    const data::ItemDef pistol = gun(6);
    Magazines magazines;
    spendRound(magazines, pistol);
    CHECK(stepReload(magazines, &pistol, true, 5) == ReloadStep::Idle); // les 5 restantes y sont déjà
    CHECK(stepReload(magazines, &pistol, true, 6) == ReloadStep::Started);
}

TEST_CASE("Chargeur : six balles de pistolet, puis on recharge, et rien ne se perd") {
    Range range("pistol", "pistol_ammo", 20);
    range.hold(net::InputButton::Primary, 55); // un tir tous les 10 ticks
    CHECK(range.shots == 6);
    range.hold(net::InputButton::Primary, 20); // les mains sont prises : aucun tir
    CHECK(range.shots == 6);
    REQUIRE(range.reloads.size() == 1);
    CHECK(range.reloads[0].ticks == 48);
    range.hold(net::InputButton::Primary, 45);
    REQUIRE(range.reloads.size() == 2);
    CHECK(range.reloads[1].ticks == 0);
    CHECK(range.shots > 6);
    const auto ammo = *range.world.catalog().findItem("pistol_ammo");
    CHECK(countItem(*range.world.inventoryOf(0), ammo) + range.shots == 20);
}

TEST_CASE("Chargeur : R recharge un chargeur entamé, l'arbalète après chaque flèche") {
    Range pistol("pistol", "pistol_ammo", 20);
    pistol.hold(net::InputButton::Primary, 2);
    pistol.hold(net::InputButton::Reload, 12);
    CHECK(pistol.shots == 1);
    CHECK(pistol.reloads.size() == 1);

    Range crossbow("crossbow", "arrow", 3);
    crossbow.hold(net::InputButton::Primary, 20 * 9);
    CHECK(crossbow.shots == 3);
    CHECK(crossbow.reloads.size() == 4); // la dernière flèche partie, plus rien à recharger
}
