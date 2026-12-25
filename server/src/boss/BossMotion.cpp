#include "boss/BossMotion.hpp"

#include <algorithm>
#include <array>
#include <cmath>
#include <numbers>

namespace odyssee::server {

namespace {

constexpr double kMaxClimb = 1.0; ///< dénivelé franchi sur la longueur de son corps
constexpr double kSteepest = 0.45;           ///< pente tolérée sous un corps long
constexpr int kProbes = 12;
constexpr double kAhead = 45.0 * kDegree;   ///< assez en face pour avancer
constexpr double kNudge = 0.25;             ///< mètres par tick, pour se dégager
constexpr std::uint32_t kDetourTicks = 24;
constexpr std::array kLookAhead{0.6, 1.5, 2.6};
constexpr std::array kDetours{30.0, 55.0, 80.0, 110.0, 145.0};

std::int32_t units(double meters) {
    return static_cast<std::int32_t>(std::lround(meters * net::kPositionUnitsPerMeter));
}

/// Le sol sous un point, cherché d'un peu plus haut que ses pieds.
double groundAt(const Spot& spot, double stride, const sim::Terrain& terrain) {
    const auto at = toUnits(spot);
    return terrain.groundBelow(at[0], at[1], at[2] + units(stride)) /
           static_cast<double>(net::kPositionUnitsPerMeter);
}

/// Le point n° k du pourtour : un demi-cercle autour du nez, l'autre autour de la queue.
Spot edgeOf(const BossShape& shape, const Spot& at, double yaw, int k) {
    const double around = 2.0 * std::numbers::pi * (k + 0.5) / kProbes;
    const double end = std::cos(around) > 0.0 ? shape.nose : shape.tail;
    return moved(at, yaw, end + shape.radius * std::cos(around), shape.radius * std::sin(around));
}

/// Vrai si ce bord est pris : quelque chose de haut, un vide ou une falaise.
bool isTaken(const Spot& edge, const Spot& at, const BossShape& shape, const sim::Terrain& terrain) {
    const auto spot = toUnits(edge);
    const double climb = std::max(kMaxClimb, kSteepest * flatDistance(at, edge));
    return terrain.isSolid(spot[0], spot[1], spot[2] + units(shape.stride), spot[2] + units(shape.height)) ||
           std::abs(groundAt(edge, std::max(climb, shape.stride), terrain) - at.z) > climb;
}

/// Un pas au cap `heading` ; refusé s'il l'enfonce dans quelque chose. Déjà coincé, il peut toujours se dégager.
bool step(Boss& boss, double heading, double meters, const sim::Terrain& terrain) {
    Spot next = moved(boss.at, heading, meters);
    next.z = groundAt(next, boss.shape.stride, terrain);
    if (std::abs(next.z - boss.at.z) > boss.shape.stride) {
        return false;
    }
    const int taken = crowding(boss.shape, next, boss.yaw, terrain);
    if (taken > 0 && taken >= crowding(boss.shape, boss.at, boss.yaw, terrain)) {
        return false;
    }
    boss.at = next;
    return true;
}

/// Vrai si la voie est libre sur quelques mètres à ce cap, une fois tourné.
bool isClearWay(const Boss& boss, double yaw, const sim::Terrain& terrain, const ArenaRule& leavesArena) {
    for (const double meters : kLookAhead) {
        Spot at = moved(boss.at, yaw, meters);
        at.z = groundAt(at, boss.shape.stride + meters * kSteepest, terrain);
        if (leavesArena(at, yaw) || crowding(boss.shape, at, yaw, terrain) > 0) {
            return false;
        }
    }
    return true;
}

/// Choisit par où contourner : le plus petit écart libre, d'abord du côté déjà pris. Faux si tout est bouché.
bool chooseDetour(Boss& boss, double wanted, const sim::Terrain& terrain, const ArenaRule& leavesArena) {
    for (const double side : {boss.detourSide, -boss.detourSide}) {
        for (const double degrees : kDetours) {
            const double yaw = wanted + side * degrees * kDegree;
            if (isClearWay(boss, yaw, terrain, leavesArena)) {
                boss.detourSide = side;
                boss.detourYaw = yaw;
                boss.detourTicks = kDetourTicks;
                return true;
            }
        }
    }
    return false;
}

} // namespace

double turnToward(Boss& boss, double wanted, double degreesPerSecond) {
    const double most = degreesPerSecond * kDegree / kTickRate;
    const double turn = turnBetween(boss.yaw, wanted);
    boss.yaw = std::remainder(boss.yaw + std::clamp(turn, -most, most), 2.0 * std::numbers::pi);
    return std::max(0.0, std::abs(turn) - most);
}

int crowding(const BossShape& shape, const Spot& at, double yaw, const sim::Terrain& terrain) {
    int taken = 0;
    for (int k = 0; k < kProbes; ++k) {
        taken += isTaken(edgeOf(shape, at, yaw, k), at, shape, terrain) ? 1 : 0;
    }
    return taken;
}

bool stepForward(Boss& boss, double metersPerSecond, const sim::Terrain& terrain) {
    return step(boss, boss.yaw, metersPerSecond / kTickRate, terrain);
}

bool walkToward(Boss& boss, const Spot& goal, double metersPerSecond, double degreesPerSecond,
                const sim::Terrain& terrain, const ArenaRule& leavesArena) {
    const double wanted = headingTo(boss.at, goal);
    const double heading = boss.detourTicks > 0 ? boss.detourYaw : wanted;
    boss.detourTicks -= boss.detourTicks > 0 ? 1U : 0U;
    if (turnToward(boss, heading, degreesPerSecond) > kAhead) {
        return true; // il se tourne encore
    }
    const double meters = metersPerSecond / kTickRate;
    if (!leavesArena(moved(boss.at, boss.yaw, meters), boss.yaw) && step(boss, boss.yaw, meters, terrain)) {
        return true;
    }
    return chooseDetour(boss, wanted, terrain, leavesArena);
}

void makeRoom(Boss& boss, const sim::Terrain& terrain) {
    const int taken = crowding(boss.shape, boss.at, boss.yaw, terrain);
    if (taken == 0) {
        return;
    }
    Spot push{};
    for (int k = 0; k < kProbes; ++k) {
        const Spot edge = edgeOf(boss.shape, boss.at, boss.yaw, k);
        if (isTaken(edge, boss.at, boss.shape, terrain)) {
            const double away = headingTo(edge, boss.at);
            push = moved(push, away, 1.0);
        }
    }
    const double heading = std::atan2(push.y, push.x);
    Spot next = moved(boss.at, heading, kNudge);
    next.z = groundAt(next, boss.shape.stride, terrain);
    if (std::abs(next.z - boss.at.z) <= boss.shape.stride && crowding(boss.shape, next, boss.yaw, terrain) <= taken) {
        boss.at = next;
    }
}

} // namespace odyssee::server
