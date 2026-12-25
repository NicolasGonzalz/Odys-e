#include "odyssee/sim/Barrier.hpp"

#include "odyssee/sim/FixedMath.hpp"

#include <algorithm>
#include <cstdlib>

namespace odyssee::sim {

bool Barrier::touches(std::int32_t x, std::int32_t y, std::int32_t clearance) const {
    const std::int64_t reach = std::int64_t{half} + clearance;
    if (x < std::min(from[0], to[0]) - reach || x > std::max(from[0], to[0]) + reach ||
        y < std::min(from[1], to[1]) - reach || y > std::max(from[1], to[1]) + reach) {
        return false; // loin : le cas courant, et les produits qui suivent restent petits
    }

    const std::int64_t alongX = std::int64_t{to[0]} - from[0];
    const std::int64_t alongY = std::int64_t{to[1]} - from[1];
    const std::int64_t dx = std::int64_t{x} - from[0];
    const std::int64_t dy = std::int64_t{y} - from[1];
    const std::int64_t length2 = alongX * alongX + alongY * alongY;
    const std::int64_t along = dx * alongX + dy * alongY;

    if (along <= 0) {
        return dx * dx + dy * dy < reach * reach;
    }
    if (along >= length2) {
        const std::int64_t endX = std::int64_t{x} - to[0];
        const std::int64_t endY = std::int64_t{y} - to[1];
        return endX * endX + endY * endY < reach * reach;
    }
    const auto length = static_cast<std::int64_t>(isqrt(static_cast<std::uint64_t>(length2)));
    return std::abs(dx * alongY - dy * alongX) < reach * length;
}

} // namespace odyssee::sim
