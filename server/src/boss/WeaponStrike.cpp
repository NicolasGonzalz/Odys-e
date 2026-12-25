#include "boss/WeaponStrike.hpp"

#include "boss/WeaponReach.hpp"

#include <algorithm>
#include <cmath>

namespace odyssee::server {

namespace {

constexpr double kBodyRadius = 2.0;  ///< on frappe ses jambes et son bouclier, pas son centre
constexpr double kBodyHeight = 8.5;

constexpr double kArmor = 0.2;     ///< part des dégâts qui passe le blindage
constexpr double kWeakBonus = 1.0; ///< réacteur ouvert : tous les dégâts passent
constexpr double kFrontCone = 75.0;

/// Résistance du robot par type de dégâts (négative : faiblesse), dans l'ordre de DamageType.
double resistance(data::DamageType type) {
    switch (type) {
    case data::DamageType::Blunt:
        return -0.25;
    case data::DamageType::Slash:
        return 0.5;
    case data::DamageType::Pierce:
        return 0.25;
    case data::DamageType::Bullet:
        return 0.0;
    }
    return 0.0;
}

bool isInFront(const Sentinel& boss, const sim::PlayerState& player) {
    const double off = turnBetween(boss.yaw, headingTo(boss.at, toSpot(player.position)));
    return std::abs(off) < kFrontCone * kDegree;
}

bool isOpen(const Sentinel& boss) {
    return boss.move == SentinelMove::Vent ||
           (boss.move == SentinelMove::VentOpen && boss.ticks >= toTicks(kVentOpens));
}

BossStrike resolve(const Sentinel& boss, bool front, const data::AttackDef& attack) {
    const bool shielded =
        boss.move == SentinelMove::Charge || boss.move == SentinelMove::ChargeWindup;
    if (front && shielded) {
        return {0, net::BossHitKind::Shield};
    }
    const bool weak = front && isOpen(boss);
    const double raw = attack.damage * attack.pellets * (1.0 - resistance(attack.type));
    const double kept = raw * (weak ? kWeakBonus : kArmor);
    return {std::max(1, static_cast<std::int32_t>(std::lround(kept))),
            weak ? net::BossHitKind::Weak : net::BossHitKind::Armor};
}

} // namespace

std::optional<BossStrike> strikeSentinel(const Sentinel& boss, const sim::PlayerState& player,
                                         const data::AttackDef& attack,
                                         const sim::Terrain& terrain) {
    const HitBody body{boss.at, kBodyRadius, kBodyHeight};
    const bool touched = distanceHit(body, player, attack, terrain).has_value();
    if (boss.move == SentinelMove::Death || !touched) {
        return std::nullopt;
    }
    return resolve(boss, isInFront(boss, player), attack);
}

} // namespace odyssee::server
