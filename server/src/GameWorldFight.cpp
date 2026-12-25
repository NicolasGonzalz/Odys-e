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
constexpr double kReloadRadius = 30.0;  ///< au-delà, on ne distingue plus le geste

struct KitItem {
    std::string_view item;
    std::uint16_t count;
};
/// De quoi essayer un combat : une arme de chaque sorte, des munitions, des soins.
constexpr std::array<KitItem, 25> kTrialKit{{{"knife", 1},
                                            {"crowbar", 1},
                                            {"bow", 1},
                                            {"crossbow", 1},
                                            {"pistol", 1},
                                            {"shotgun", 1},
                                            {"spear", 1},
                                            {"bandage", 10},
                                            {"arrow", 40},
                                            {"pistol_ammo", 50},
                                            {"shotgun_ammo", 30},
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
                                             {"plank", 40},
                                             // De quoi boire et cuire.
                                             {"canteen", 1},
                                             {"canteen_dirty", 1},
                                             {"venison", 3},
                                             {"bird_meat", 3}}};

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
    if (arm.cooldownTicks > 0 || !inventory) {
        return;
    }
    const net::InventorySlot& held = inventory->slots[control.lastCommand.heldSlot];
    const data::ItemDef* item = held.count > 0 ? _catalog.item(data::ItemId{held.item}) : nullptr;
    if (isReloading(control, motion, arm.magazines, item) || !isHoldingPrimary(control)) {
        return;
    }
    const data::AttackDef& attack = data::attackWith(item);
    if (attack.ammo) {
        if (isMagazineEmpty(arm.magazines, *item) || !removeItem(*inventory, *attack.ammo, 1)) {
            return; // plus de munitions
        }
        spendRound(arm.magazines, *item);
        sendAround(toSpot(motion.state.position), kNoticeRadius,
                   net::WeaponFired{control.id, item->id.value});
        if (attack.type == data::DamageType::Bullet) {
            _fauna.hearShot(toSpot(motion.state.position), control.id);
        }
    }
    arm.cooldownTicks = cooldownTicksOf(attack);
    hitBosses(control, motion, attack);
    hitAnimals(control, motion, attack);
}

/// Recharge l'arme tenue s'il le faut, et le fait savoir autour. Vrai tant que les mains sont prises.
bool GameWorld::isReloading(const PlayerControl& control, const Motion& motion,
                            Magazines& magazines, const data::ItemDef* held) {
    const bool asked = control.lastCommand.isPressed(net::InputButton::Reload);
    const bool fed = held && held->attack && held->attack->ammo;
    const std::uint32_t ammo = fed ? countItem(*inventoryOf(control.id), *held->attack->ammo) : 0;
    const ReloadStep step = stepReload(magazines, held, asked, ammo);
    if (step == ReloadStep::Started || step == ReloadStep::Done) {
        const std::uint32_t ticks = step == ReloadStep::Started ? magazines.ticksLeft : 0;
        sendAround(toSpot(motion.state.position), kReloadRadius,
                   net::WeaponReload{control.id, held->id.value, static_cast<std::uint16_t>(ticks)});
    }
    return step == ReloadStep::Started || step == ReloadStep::Busy;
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
