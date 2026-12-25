#include "boss/WeaponStrike.hpp"

#include "boss/Sight.hpp"

#include <algorithm>
#include <cmath>

namespace odyssee::server {

namespace {

constexpr double kBodyRadius = 2.0;  ///< on frappe ses jambes et son bouclier, pas son centre
constexpr double kBodyHeight = 8.5;
constexpr double kMeleeCone = 55.0;
constexpr double kMeleeHeight = 3.5; ///< écart de hauteur au plus, au corps à corps
constexpr double kEyes = 1.6;
constexpr double kCrouchedEyes = 1.0;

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

bool isReached(const Sentinel& boss, const sim::PlayerState& player, double reach) {
    const Spot feet = toSpot(player.position);
    const double distance = flatDistance(feet, boss.at);
    if (distance > reach + kBodyRadius || std::abs(feet.z - boss.at.z) > kMeleeHeight) {
        return false;
    }
    const double look = net::dequantizeYaw(player.yaw) * kDegree;
    const double off = std::abs(turnBetween(look, headingTo(feet, boss.at)));
    return off < kMeleeCone * kDegree || distance < 0.5;
}

/// La ligne du regard croise le cylindre de son corps, à portée et sans mur devant.
bool isShot(const Sentinel& boss, const sim::PlayerState& player, double reach,
            const sim::Terrain& terrain) {
    Spot eyes = toSpot(player.position);
    eyes.z += player.has(sim::kCrouched) ? kCrouchedEyes : kEyes;
    const double look = net::dequantizeYaw(player.yaw) * kDegree;
    const double off = turnBetween(look, headingTo(eyes, boss.at));
    const double distance = flatDistance(eyes, boss.at);
    const bool inLine = std::cos(off) > 0.0 && std::abs(std::sin(off)) * distance < kBodyRadius;
    const double away = std::max(0.0, distance - kBodyRadius);
    if (!inLine || away > reach) {
        return false;
    }
    Spot hit = moved(eyes, look, away);
    hit.z += std::tan(net::dequantizePitch(player.pitch) * kDegree) * away;
    return hit.z > boss.at.z && hit.z < boss.at.z + kBodyHeight && isClear(terrain, eyes, hit);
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
    const double reach = attack.reachCm / 100.0;
    const bool touched = attack.ammo ? isShot(boss, player, reach, terrain)
                                     : isReached(boss, player, reach);
    if (boss.move == SentinelMove::Death || !touched) {
        return std::nullopt;
    }
    return resolve(boss, isInFront(boss, player), attack);
}

} // namespace odyssee::server
