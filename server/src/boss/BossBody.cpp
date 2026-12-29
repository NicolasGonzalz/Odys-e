#include "boss/BossBody.hpp"

#include <algorithm>
#include <cmath>

namespace odyssee::server {

Spot nearestOnBody(const Boss& boss, const Spot& spot) {
    const double off = turnBetween(boss.yaw, headingTo(boss.at, spot));
    const double along = std::cos(off) * flatDistance(boss.at, spot);
    return moved(boss.at, boss.yaw, std::clamp(along, boss.shape.tail, boss.shape.nose));
}

} // namespace odyssee::server
