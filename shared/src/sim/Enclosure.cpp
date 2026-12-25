#include "odyssee/sim/Enclosure.hpp"

#include "odyssee/sim/FixedMath.hpp"

#include <cstdlib>

namespace odyssee::sim {

bool Enclosure::covers(std::int32_t atX, std::int32_t atY) const {
    const std::int64_t dx = std::int64_t{atX} - x;
    const std::int64_t dy = std::int64_t{atY} - y;
    const std::int64_t farthest = std::int64_t{halfLength} + halfWidth;
    if (std::abs(dx) > farthest || std::abs(dy) > farthest) {
        return false; // loin : et les produits qui suivent ne peuvent pas déborder
    }
    if (halfWidth == 0) {
        return dx * dx + dy * dy <= std::int64_t{halfLength} * halfLength;
    }
    const std::int64_t c = cosQ15(yaw);
    const std::int64_t s = sinQ15(yaw);
    const std::int64_t along = std::abs(dx * c + dy * s);
    const std::int64_t aside = std::abs(dy * c - dx * s);
    return along <= std::int64_t{halfLength} * kQ15One && aside <= std::int64_t{halfWidth} * kQ15One;
}

bool Enclosure::holds(const std::array<std::int32_t, 3>& feet) const {
    return feet[2] >= bottom && feet[2] <= top && covers(feet[0], feet[1]);
}

} // namespace odyssee::sim
