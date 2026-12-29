#include "fauna/AnimalStrike.hpp"

#include <algorithm>
#include <cmath>

namespace odyssee::server {

namespace {

constexpr double kForgiving = 0.15;   ///< on vise un petit animal avec un peu d'indulgence
constexpr double kCarcassHeight = 0.6;
constexpr double kSpreadFrom = 6.0;   ///< au-delà, une partie des plombs passe à côté

double pelletsOnTarget(const data::AttackDef& attack, double distance) {
    const double kept = std::clamp(kSpreadFrom / std::max(distance, 0.1), 0.0, 1.0);
    return attack.pellets > 1 ? std::max(1.0, attack.pellets * kept) : attack.pellets;
}

} // namespace

std::optional<double> distanceHit(const Animal& animal, const sim::PlayerState& player,
                                  const data::AttackDef& attack, const sim::Terrain& terrain) {
    const double radius = animal.kind->bodyRadiusCm / 100.0 + kForgiving;
    const double height = animal.dead() ? kCarcassHeight : animal.kind->bodyHeightCm / 100.0;
    return distanceHit(HitBody{animal.shownAt(), radius, height}, player, attack, terrain);
}

std::int32_t damageTo(const data::CreatureDef& kind, const data::AttackDef& attack, double distance) {
    const double resist = kind.resistPercent[static_cast<std::size_t>(attack.type)] / 100.0;
    const double raw = attack.damage * pelletsOnTarget(attack, distance) * (1.0 - resist);
    return std::max(1, static_cast<std::int32_t>(std::lround(raw)));
}

std::vector<data::ItemStack> spoilsOf(const data::CreatureDef& kind, bool blade) {
    std::vector<data::ItemStack> spoils = kind.loot;
    if (blade) {
        spoils.insert(spoils.end(), kind.skins.begin(), kind.skins.end());
        return spoils;
    }
    for (data::ItemStack& stack : spoils) {
        stack.count = static_cast<std::uint16_t>((stack.count + 1) / 2);
    }
    return spoils;
}

} // namespace odyssee::server
