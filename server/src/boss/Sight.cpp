#include "boss/Sight.hpp"

#include <algorithm>
#include <cmath>

namespace odyssee::server {

namespace {

constexpr double kSampleStep = 0.5;  ///< mètres entre deux points testés
constexpr double kIgnoredEnd = 0.75; ///< autour de la cible : ce qu'elle touche ne la cache pas

bool isFree(const sim::Terrain& terrain, const Spot& spot) {
    const auto at = toUnits(spot);
    return terrain.groundHeight(at[0], at[1]) <= at[2] &&
           !terrain.isSolid(at[0], at[1], at[2] - 8, at[2] + 8);
}

} // namespace

bool isClear(const sim::Terrain& terrain, const Spot& from, const Spot& to) {
    const double length = std::hypot(to.x - from.x, to.y - from.y, to.z - from.z);
    for (double done = kSampleStep; done < length - kIgnoredEnd; done += kSampleStep) {
        const double t = done / length;
        const Spot spot{std::lerp(from.x, to.x, t), std::lerp(from.y, to.y, t),
                        std::lerp(from.z, to.z, t)};
        if (!isFree(terrain, spot)) {
            return false;
        }
    }
    return true;
}

Spot chestOf(const Fighter& fighter) {
    return {fighter.feet.x, fighter.feet.y, fighter.feet.z + (fighter.crouched ? 0.6 : 1.3)};
}

bool canSee(const Sentinel& boss, const Fighter& fighter, const sim::Terrain& terrain) {
    const Spot eye{boss.at.x, boss.at.y, boss.at.z + kEyeHeight};
    return isClear(terrain, eye, chestOf(fighter));
}

} // namespace odyssee::server
