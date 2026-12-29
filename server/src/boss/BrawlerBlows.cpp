#include "boss/BrawlerBlows.hpp"

#include "boss/SentinelAttacks.hpp"
#include "boss/Sight.hpp"

#include <algorithm>
#include <cmath>

namespace odyssee::server {

namespace {

constexpr double kTick = 1.0 / kTickRate;
constexpr double kPlayerWidth = 0.4;
constexpr double kOffGround = 0.35;   ///< plus haut que ça, on est passé par-dessus
constexpr double kReachUp = 3.5;      ///< écart de hauteur au plus

double secondsShown(const Brawler& boss) {
    return (static_cast<double>(boss.ticks) - kShownLateTicks) / kTickRate;
}

double progress(const BossBlowDef& blow, double seconds) {
    const double length = std::max(blow.until - blow.from, kTick);
    return std::clamp((seconds - blow.from) / length, 0.0, 1.0);
}

/// Le coup est en train de porter. Un coup d'un instant porte pendant un seul tick.
bool isLive(const BossBlowDef& blow, double seconds) {
    return seconds >= blow.from - 1e-9 && seconds < std::max(blow.until, blow.from + kTick) - 1e-9;
}

Spot centerOf(const Brawler& boss, const BossBlowDef& blow) {
    return moved(boss.at, boss.yaw, blow.ahead, blow.aside);
}

bool isInRing(const Brawler& boss, const BossBlowDef& blow, double seconds, const Spot& feet) {
    const double before = progress(blow, seconds - kTick) * blow.reach;
    const double now = progress(blow, seconds) * blow.reach;
    const double away = flatDistance(centerOf(boss, blow), feet);
    return away >= before - kPlayerWidth && away <= now + kPlayerWidth;
}

bool isInCone(const Brawler& boss, const BossBlowDef& blow, double seconds, const Spot& feet) {
    const double yaw = std::lerp(blow.yawFrom, blow.yawTo, progress(blow, seconds)) * kDegree;
    const double off = turnBetween(boss.yaw + yaw, headingTo(boss.at, feet));
    return flatDistance(boss.at, feet) < blow.reach && std::abs(off) < blow.half * kDegree;
}

bool isUnderRunner(const Brawler& boss, const BossBlowDef& blow, double seconds, const Spot& feet) {
    const double ahead = std::lerp(blow.ahead, blow.reach, progress(blow, seconds));
    return flatDistance(moved(boss.at, boss.yaw + blow.yawFrom * kDegree, ahead), feet) < blow.half + kPlayerWidth;
}

bool covers(const Brawler& boss, const BossBlowDef& blow, double seconds, const Spot& feet) {
    switch (blow.shape) {
    case HitShape::Disk:
        return flatDistance(centerOf(boss, blow), feet) < blow.reach + kPlayerWidth;
    case HitShape::Ring:
        return isInRing(boss, blow, seconds, feet);
    case HitShape::Cone:
        return isInCone(boss, blow, seconds, feet);
    case HitShape::Runner:
        return isUnderRunner(boss, blow, seconds, feet);
    }
    return false;
}

bool escapes(const Brawler& boss, const BossBlowDef& blow, const Fighter& fighter,
             const sim::Terrain& terrain) {
    const double above = fighter.feet.z - boss.at.z;
    if (std::abs(above) > kReachUp || (blow.jumpable && !fighter.grounded && above > kOffGround)) {
        return true;
    }
    const Spot mouth{boss.at.x, boss.at.y, boss.at.z + boss.shape.eye * 0.6};
    return blow.stopped && !isClear(terrain, mouth, chestOf(fighter));
}

/// De quel côté on est poussé : loin de ce qui frappe.
double pushYaw(const Brawler& boss, const BossBlowDef& blow, const Spot& feet) {
    const bool local = blow.shape == HitShape::Disk || blow.shape == HitShape::Ring;
    return headingTo(local ? centerOf(boss, blow) : boss.at, feet);
}

/// Le bélier : tout ce qui est juste devant, sur sa largeur, est percuté et rejeté sur le côté.
void ram(Brawler& boss, std::span<const Fighter> fighters, std::vector<Blow>& blows) {
    const RamDef& ram = boss.sheet->ram;
    for (const Fighter& fighter : fighters) {
        const double distance = flatDistance(boss.at, fighter.feet);
        const double off = turnBetween(boss.yaw, headingTo(boss.at, fighter.feet));
        const double ahead = std::cos(off) * distance;
        const double aside = std::sin(off) * distance;
        const bool inFront = ahead > -0.5 && ahead < ram.ahead && std::abs(aside) < ram.half &&
                             std::abs(fighter.feet.z - boss.at.z) < kReachUp;
        if (inFront && marks(boss.alreadyHit[0], fighter.id)) {
            const double side = aside < 0.0 ? -35.0 : 35.0;
            blows.push_back({fighter.id, ram.damage, boss.yaw + side * kDegree, 10.0, 4.5});
        }
    }
}

void strike(Brawler& boss, std::size_t rank, std::span<const Fighter> fighters,
            const sim::Terrain& terrain, std::vector<Blow>& blows) {
    const BossBlowDef& blow = boss.sheet->blows[rank];
    const double seconds = secondsShown(boss);
    if (blow.move != boss.move || !isLive(blow, seconds) ||
        (blow.everyTicks > 0 && boss.ticks % blow.everyTicks != 0)) {
        return;
    }
    for (const Fighter& fighter : fighters) {
        if (!covers(boss, blow, seconds, fighter.feet) || escapes(boss, blow, fighter, terrain)) {
            continue;
        }
        if (blow.everyTicks > 0 || marks(boss.alreadyHit[rank], fighter.id)) {
            blows.push_back({fighter.id, blow.damage, pushYaw(boss, blow, fighter.feet), blow.push,
                             blow.lift, blow.toxin, blow.gas});
        }
    }
}

} // namespace

std::vector<Blow> brawlerBlows(Brawler& boss, std::span<const Fighter> fighters,
                               const sim::Terrain& terrain) {
    std::vector<Blow> blows;
    for (std::size_t rank = 0; rank < boss.sheet->blows.size(); ++rank) {
        strike(boss, rank, fighters, terrain, blows);
    }
    if (boss.attack != nullptr && boss.attack->charge && boss.move == boss.attack->move + 1) {
        ram(boss, fighters, blows);
    }
    return blows;
}

} // namespace odyssee::server
