#include "odyssee/sim/ObstacleTerrain.hpp"

#include <algorithm>

namespace odyssee::sim {

std::int32_t ObstacleTerrain::groundHeight(std::int32_t x, std::int32_t y) const {
    return _base->groundHeight(x, y);
}

std::int32_t ObstacleTerrain::groundBelow(std::int32_t x, std::int32_t y, std::int32_t z) const {
    std::int32_t ground = _base->groundBelow(x, y, z);
    for (const Obstacle& obstacle : _obstacles) {
        if (obstacle.top <= z && obstacle.top > ground && touches(obstacle, x, y)) {
            ground = obstacle.top;
        }
    }
    return ground;
}

bool ObstacleTerrain::isSolid(std::int32_t x, std::int32_t y, std::int32_t bottom,
                              std::int32_t top) const {
    if (_base->isSolid(x, y, bottom, top)) {
        return true;
    }
    const bool walled = std::ranges::any_of(_barriers, [&](const Barrier& barrier) {
        return barrier.bottom < top && barrier.top > bottom && barrier.touches(x, y, _clearance);
    });
    return walled || std::ranges::any_of(_obstacles, [&](const Obstacle& obstacle) {
        return obstacle.bottom < top && obstacle.top > bottom && touches(obstacle, x, y);
    });
}

const Enclosure* ObstacleTerrain::enclosureAround(const std::array<std::int32_t, 3>& feet) const {
    const auto found = std::ranges::find_if(
        _enclosures, [&](const Enclosure& enclosure) { return enclosure.holds(feet); });
    return found == _enclosures.end() ? nullptr : &*found;
}

bool ObstacleTerrain::touches(const Obstacle& obstacle, std::int32_t x, std::int32_t y) const {
    const std::int64_t reach = std::int64_t{obstacle.radius} + _clearance;
    const std::int64_t dx = std::int64_t{x} - obstacle.x;
    const std::int64_t dy = std::int64_t{y} - obstacle.y;
    return dx * dx + dy * dy < reach * reach;
}

} // namespace odyssee::sim
