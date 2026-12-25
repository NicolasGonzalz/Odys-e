// Les coups des joueurs avec ce qu'ils tiennent en main (docs/COMBAT.md), et la partie d'essai.
#include "GameWorld.hpp"

#include "boss/SentinelBrain.hpp"
#include "boss/WeaponStrike.hpp"

#include <algorithm>
#include <array>
#include <string_view>

namespace odyssee::server {

namespace {

constexpr double kNoticeRadius = 120.0; ///< qui voit et entend un coup

struct KitItem {
    std::string_view item;
    std::uint16_t count;
};
/// De quoi essayer un combat : une arme de chaque sorte, des munitions, des soins.
constexpr std::array<KitItem, 17> kTrialKit{{{"crowbar", 1},
                                            {"spear", 1},
                                            {"crossbow", 1},
                                            {"pistol", 1},
                                            {"bandage", 10},
                                            {"arrow", 40},
                                            {"pistol_ammo", 60},
                                             // De quoi bâtir un camp et essayer l'artisanat.
                                             {"workbench", 1},
                                             {"forge", 1},
                                             {"campfire", 1},
                                             {"chest", 1},
                                             {"sleeping_bag", 1},
                                             {"wood_log", 20},
                                             {"stone", 40},
                                             {"fiber", 60},
                                             {"ore", 30},
                                             {"plank", 40}}};

std::uint32_t cooldownTicksOf(const data::AttackDef& attack) {
    return std::max<std::uint32_t>(1, (attack.cooldownMs * kTickRate + 500) / 1000);
}

} // namespace

/// Vrai si le joueur tient l'action principale (récolter, frapper) : son dernier input appliqué
/// l'indique, et ce n'est pas un vieil input rejoué pour un client devenu muet.
bool GameWorld::isHoldingPrimary(const PlayerControl& control) {
    return control.lastProcessedInput != 0 && control.guessedInARow < kMaxGuessedInputs &&
           control.lastCommand.isPressed(net::InputButton::Primary);
}

void GameWorld::fightWith(const PlayerControl& control, const Motion& motion, WeaponArm& arm) {
    if (arm.cooldownTicks > 0) {
        --arm.cooldownTicks;
    }
    Inventory* inventory = mutableInventoryOf(control.id);
    if (arm.cooldownTicks > 0 || !inventory || !isHoldingPrimary(control)) {
        return;
    }
    const net::InventorySlot& held = inventory->slots[control.lastCommand.heldSlot];
    const data::ItemDef* item = held.count > 0 ? _catalog.item(data::ItemId{held.item}) : nullptr;
    const data::AttackDef& attack = data::attackWith(item);
    if (attack.ammo) {
        if (!removeItem(*inventory, *attack.ammo, 1)) {
            return; // plus de munitions
        }
        sendAround(toSpot(motion.state.position), kNoticeRadius,
                   net::WeaponFired{control.id, item->id.value});
    }
    arm.cooldownTicks = cooldownTicksOf(attack);
    hitBosses(control, motion, attack);
}

void GameWorld::hitBosses(const PlayerControl& control, const Motion& motion,
                          const data::AttackDef& attack) {
    for (BossLair& lair : _bosses) {
        const auto strike = strikeSentinel(lair.boss, motion.state, attack, _movement);
        if (!strike) {
            continue;
        }
        const net::EntityId id = lair.boss.id;
        hurtSentinel(lair.boss, strike->damage, control.id);
        sendAround(lair.boss.at, kNoticeRadius,
                   net::BossHit{id, control.id, strike->kind,
                                static_cast<std::uint16_t>(strike->damage)});
    }
}

void GameWorld::sendAround(const Spot& center, double radius, const net::GameEvent& event) {
    for (net::PlayerId id = 0; id < kMaxPlayers; ++id) {
        const Motion* motion = motionComponentOf(id);
        if (motion && flatDistance(center, toSpot(motion->state.position)) <= radius) {
            _outbox[id].push_back(event);
        }
    }
}

void GameWorld::startTrialAt(double x, double y) {
    Spot spot{x, y, 0.0};
    const auto at = toUnits(spot);
    _spawn.position = {at[0], at[1], _terrain->groundHeight(at[0], at[1])};
    _trial = true;
    if (!_bosses.empty()) { // face au premier boss : c'est lui qu'on vient essayer
        spot.z = 0.0;
        _spawn.yaw = toYawUnits(headingTo(spot, _bosses.front().boss.home));
    }
}

void GameWorld::giveTrialKit(net::PlayerId player) {
    for (const KitItem& kit : kTrialKit) {
        const auto item = _trial ? _catalog.findItem(kit.item) : std::nullopt;
        if (item) {
            (void)giveItem(player, *item, kit.count);
        }
    }
}

} // namespace odyssee::server
