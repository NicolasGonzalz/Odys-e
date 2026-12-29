#include "Magazines.hpp"

#include "odyssee/core/Config.hpp"

#include <algorithm>

namespace odyssee::server {

namespace {

std::uint8_t spentOf(const Magazines& magazines, data::ItemId weapon) {
    const auto found = magazines.spent.find(weapon.value);
    return found == magazines.spent.end() ? std::uint8_t{0} : found->second;
}

/// Vrai s'il faut et si l'on peut remettre des munitions dans cette arme.
bool wantsReload(const Magazines& magazines, const data::ItemDef& weapon, bool asked,
                 std::uint32_t ammo) {
    const std::uint8_t spent = spentOf(magazines, weapon.id);
    if (spent == 0) {
        return false;
    }
    const std::uint32_t loaded = static_cast<std::uint32_t>(weapon.attack->magazine - spent);
    return ammo > loaded && (asked || loaded == 0);
}

void stopReload(Magazines& magazines) {
    magazines.reloading.reset();
    magazines.ticksLeft = 0;
}

ReloadStep continueReload(Magazines& magazines) {
    if (--magazines.ticksLeft > 0) {
        return ReloadStep::Busy;
    }
    magazines.spent.erase(magazines.reloading->value);
    stopReload(magazines);
    return ReloadStep::Done;
}

} // namespace

std::uint32_t reloadTicksOf(const data::AttackDef& attack) {
    return std::max<std::uint32_t>(1, (attack.reloadMs * kTickRate + 500) / 1000);
}

void spendRound(Magazines& magazines, const data::ItemDef& weapon) {
    if (weapon.attack && weapon.attack->magazine > 0) {
        std::uint8_t& spent = magazines.spent[weapon.id.value];
        spent = std::min(static_cast<std::uint8_t>(spent + 1), weapon.attack->magazine);
    }
}

bool isMagazineEmpty(const Magazines& magazines, const data::ItemDef& weapon) {
    return weapon.attack && weapon.attack->magazine > 0 &&
           spentOf(magazines, weapon.id) >= weapon.attack->magazine;
}

ReloadStep stepReload(Magazines& magazines, const data::ItemDef* held, bool asked,
                      std::uint32_t ammo) {
    if (magazines.reloading && (!held || held->id != *magazines.reloading)) {
        stopReload(magazines);
    }
    if (magazines.reloading) {
        return continueReload(magazines);
    }
    if (!held || !held->attack || held->attack->magazine == 0 ||
        !wantsReload(magazines, *held, asked, ammo)) {
        return ReloadStep::Idle;
    }
    magazines.reloading = held->id;
    magazines.ticksLeft = reloadTicksOf(*held->attack);
    return ReloadStep::Started;
}

} // namespace odyssee::server
