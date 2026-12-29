#include "fauna/AnimalMotion.hpp"

#include <algorithm>
#include <array>
#include <cmath>
#include <numbers>

namespace odyssee::server {

namespace {

constexpr double kTurnRate = 260.0; ///< degrés par seconde, en marchant
constexpr double kStep = 0.45;      ///< marche franchie sans effort
constexpr double kSteepest = 1.0;   ///< 45 degrés
constexpr double kDeepest = -0.35;  ///< il patauge jusque-là, pas plus
constexpr double kFlightTurn = 95.0;
constexpr double kClimbRate = 4.5; ///< m/s
constexpr double kClearance = 1.5; ///< au-dessus du sol et des toits, en vol
/// Détours essayés, du plus petit au plus grand (degrés).
constexpr std::array<double, 9> kDetours{0.0, 25.0, -25.0, 50.0, -50.0, 80.0, -80.0, 125.0, -125.0};

std::int32_t units(double meters) {
    return static_cast<std::int32_t>(std::lround(meters * net::kPositionUnitsPerMeter));
}

/// Vrai si son corps tient en `spot` : rien de solide au poitrail ni sur les flancs.
bool fits(const Animal& animal, const Spot& spot, double heading, const sim::Terrain& terrain) {
    const double radius = animal.kind->bodyRadiusCm / 100.0;
    const double top = animal.kind->bodyHeightCm / 100.0;
    const std::array<Spot, 3> edges{moved(spot, heading, radius), moved(spot, heading, 0.0, radius * 0.7),
                                    moved(spot, heading, 0.0, -radius * 0.7)};
    return std::ranges::none_of(edges, [&](const Spot& edge) {
        const auto at = toUnits(edge);
        return terrain.isSolid(at[0], at[1], at[2] + units(kStep), at[2] + units(std::max(top, 0.6)));
    });
}

bool tryStep(Animal& animal, double heading, double length, const sim::Terrain& terrain) {
    Spot next = moved(animal.at, heading, length);
    next.z = groundUnder(next, terrain);
    const double climb = std::abs(next.z - animal.at.z);
    if (climb > kStep * 0.5 + kSteepest * length || next.z < kDeepest ||
        !fits(animal, next, heading, terrain)) {
        return false;
    }
    animal.at = next;
    return true;
}

} // namespace

double groundUnder(const Spot& spot, const sim::Terrain& terrain) {
    const auto at = toUnits(spot);
    return terrain.groundBelow(at[0], at[1], at[2] + units(kStep * 2.0)) /
           static_cast<double>(net::kPositionUnitsPerMeter);
}

bool isDry(const Spot& spot, const sim::Terrain& terrain) {
    return groundUnder(spot, terrain) >= kDeepest;
}

double turnAnimal(Animal& animal, double wanted, double degreesPerSecond) {
    const double most = degreesPerSecond * kDegree / kTickRate;
    const double turn = turnBetween(animal.yaw, wanted);
    animal.yaw = std::remainder(animal.yaw + std::clamp(turn, -most, most), 2.0 * std::numbers::pi);
    return std::max(0.0, std::abs(turn) - most);
}

bool walkToward(Animal& animal, double wanted, double metersPerSecond, const sim::Terrain& terrain) {
    turnAnimal(animal, wanted, kTurnRate);
    const double length = metersPerSecond / kTickRate;
    for (const double detour : kDetours) {
        const double heading = animal.yaw + detour * kDegree;
        if (tryStep(animal, heading, length, terrain)) {
            if (detour != 0.0) {
                turnAnimal(animal, heading, kTurnRate * 2.0); // il longe l'obstacle, sans marcher en crabe
            }
            return true;
        }
    }
    return false;
}

void flyToward(Animal& bird, const Spot& goal, double metersPerSecond, const sim::Terrain& terrain) {
    turnAnimal(bird, headingTo(bird.at, goal), kFlightTurn);
    bird.at = moved(bird.at, bird.yaw, metersPerSecond / kTickRate);
    const auto at = toUnits(bird.at);
    const double floor = terrain.groundHeight(at[0], at[1]) /
                         static_cast<double>(net::kPositionUnitsPerMeter);
    const double wanted = std::max(goal.z, std::max(floor, 0.0) + kClearance);
    const double most = kClimbRate / kTickRate;
    bird.at.z += std::clamp(wanted - bird.at.z, -most, most);
    bird.at.z = std::max(bird.at.z, floor + 0.3);
}

} // namespace odyssee::server
