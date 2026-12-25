#include "boss/WeaponStrike.hpp"

#include "boss/WeaponReach.hpp"

#include <algorithm>
#include <cmath>

namespace odyssee::server {

namespace {

constexpr double kArmor = 0.2;     ///< part des dégâts qui passe le blindage
constexpr double kWeakBonus = 1.0; ///< réacteur ouvert : tous les dégâts passent
constexpr double kFrontCone = 75.0;
constexpr int kSlices = 4;
constexpr double kExposed = 0.55;   ///< point faible toujours exposé, mais boss debout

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

std::int32_t atLeastOne(double damage) {
    return std::max(1, static_cast<std::int32_t>(std::lround(damage)));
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
    return {atLeastOne(kept),
            weak ? net::BossHitKind::Weak : net::BossHitKind::Armor};
}

/// Son corps est long : on essaie un cylindre après l'autre, de la queue au nez.
bool isTouched(const Boss& boss, const sim::PlayerState& player, const data::AttackDef& attack,
               const sim::Terrain& terrain) {
    const BossShape& shape = boss.shape;
    for (int k = 0; k < kSlices; ++k) {
        const double along = shape.tail + (shape.nose - shape.tail) * k / (kSlices - 1);
        const HitBody slice{moved(boss.at, boss.yaw, along), shape.strikeRadius, shape.strikeHeight};
        if (distanceHit(slice, player, attack, terrain)) {
            return true;
        }
    }
    return false;
}

bool isOpen(const Brawler& boss) {
    return boss.move == common_move::Open ||
           (boss.move == common_move::OpenStart && boss.ticks * 2 >= boss.sheet->ticksOf(boss.move));
}

/// Part des dégâts qui passe, vu d'où frappe le joueur ; au-dessus du blindage, c'est le point faible.
double shareOf(const Brawler& boss, const sim::PlayerState& player) {
    const WeakSpotDef& weak = boss.sheet->weak;
    const double from = headingTo(boss.at, toSpot(player.position));
    const bool aligned =
        std::abs(turnBetween(boss.yaw + weak.yaw * kDegree, from)) < weak.cone * kDegree;
    if (aligned && isOpen(boss)) {
        return 1.0;
    }
    return aligned && weak.always ? kExposed : boss.sheet->armor;
}

} // namespace

std::optional<BossStrike> strikeSentinel(const Sentinel& boss, const sim::PlayerState& player,
                                         const data::AttackDef& attack,
                                         const sim::Terrain& terrain) {
    if (boss.move == SentinelMove::Death || !isTouched(boss, player, attack, terrain)) {
        return std::nullopt;
    }
    return resolve(boss, isInFront(boss, player), attack);
}

std::optional<BossStrike> strikeBrawler(const Brawler& boss, const sim::PlayerState& player,
                                        const data::AttackDef& attack, const sim::Terrain& terrain) {
    if (boss.move == common_move::Death || !isTouched(boss, player, attack, terrain)) {
        return std::nullopt;
    }
    const double share = shareOf(boss, player);
    const double resisted = boss.sheet->resistances[static_cast<std::size_t>(attack.type)];
    const double raw = attack.damage * attack.pellets * (1.0 - resisted);
    return BossStrike{atLeastOne(raw * share), share > boss.sheet->armor ? net::BossHitKind::Weak
                                                                         : net::BossHitKind::Armor};
}

} // namespace odyssee::server
