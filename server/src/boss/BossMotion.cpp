#include "boss/BossMotion.hpp"

#include <algorithm>
#include <cmath>
#include <numbers>

namespace odyssee::server {

namespace {

constexpr double kBodyRadius = 1.6;
constexpr double kStride = 1.0;     ///< elle enjambe ce qui est plus bas (clôture, petit rocher)
constexpr double kBodyHeight = 8.5;
constexpr double kMaxClimb = 1.0;   ///< dénivelé franchi sur la longueur de son corps
constexpr int kProbes = 8;

std::int32_t units(double meters) {
    return static_cast<std::int32_t>(std::lround(meters * net::kPositionUnitsPerMeter));
}

/// Le sol sous un point, cherché d'un peu plus haut que ses pieds.
double groundAt(const Spot& spot, const sim::Terrain& terrain) {
    const auto at = toUnits(spot);
    return terrain.groundBelow(at[0], at[1], at[2] + units(kStride)) /
           static_cast<double>(net::kPositionUnitsPerMeter);
}

/// Vrai si son corps tient en `spot` : rien de haut sur son pourtour, pas de vide ni de falaise.
bool fits(const Spot& spot, const sim::Terrain& terrain) {
    for (int k = 0; k < kProbes; ++k) {
        const double around = 2.0 * std::numbers::pi * k / kProbes;
        const Spot edge = moved(spot, around, kBodyRadius);
        const auto at = toUnits(edge);
        if (terrain.isSolid(at[0], at[1], at[2] + units(kStride), at[2] + units(kBodyHeight)) ||
            std::abs(groundAt(edge, terrain) - spot.z) > kMaxClimb) {
            return false;
        }
    }
    return true;
}

} // namespace

double turnToward(Sentinel& boss, double wanted, double degreesPerSecond) {
    const double most = degreesPerSecond * kDegree / kTickRate;
    const double turn = turnBetween(boss.yaw, wanted);
    boss.yaw = std::remainder(boss.yaw + std::clamp(turn, -most, most), 2.0 * std::numbers::pi);
    return std::max(0.0, std::abs(turn) - most);
}

bool stepForward(Sentinel& boss, double metersPerSecond, const sim::Terrain& terrain) {
    Spot next = moved(boss.at, boss.yaw, metersPerSecond / kTickRate);
    next.z = groundAt(next, terrain);
    if (std::abs(next.z - boss.at.z) > kStride || !fits(next, terrain)) {
        return false;
    }
    boss.at = next;
    return true;
}

} // namespace odyssee::server
