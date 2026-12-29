#include "fauna/AnimalSenses.hpp"

#include "boss/Sight.hpp"

#include <cmath>
#include <limits>

namespace odyssee::server {

namespace {

constexpr double kCrouched = 0.4;
constexpr double kSprinting = 1.35;
constexpr double kNightHunter = 1.4; ///< la nuit, la meute repère de plus loin
constexpr double kBehind = 0.55;
constexpr double kBlindAngle = 115.0 * kDegree;
constexpr std::uint32_t kLookEveryTicks = 4;

} // namespace

double noticeDistance(const Animal& animal, const Fighter& fighter) {
    const double stance = fighter.crouched ? kCrouched : (fighter.sprinting ? kSprinting : 1.0);
    const double off = std::abs(turnBetween(animal.yaw, headingTo(animal.at, fighter.feet)));
    return animal.sight() * stance * (off > kBlindAngle ? kBehind : 1.0);
}

const Fighter* noticed(const Animal& animal, const Surroundings& around) {
    const bool prowls = around.night && animal.kind->temper == data::Temper::Hunter;
    const double keen = prowls ? kNightHunter : 1.0;
    const Fighter* nearest = nullptr;
    double least = std::numeric_limits<double>::max();
    const Spot eyes{animal.at.x, animal.at.y, animal.at.z + animal.kind->bodyHeightCm / 100.0};
    for (const Fighter& fighter : around.fighters) {
        const double distance = flatDistance(animal.at, fighter.feet);
        if (distance < least && distance < noticeDistance(animal, fighter) * keen &&
            isClear(around.terrain, eyes, chestOf(fighter))) {
            nearest = &fighter;
            least = distance;
        }
    }
    return nearest;
}

bool isLookingUp(const Animal& animal) {
    return (animal.ticks + animal.id) % kLookEveryTicks == 0;
}

} // namespace odyssee::server
