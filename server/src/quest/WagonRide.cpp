#include "quest/WagonRide.hpp"

#include "odyssee/sim/FixedMath.hpp"

#include <cstdlib>

namespace odyssee::server {

namespace {

constexpr std::int32_t kCabinHeight = 3 * 256;

} // namespace

bool isAboard(const std::array<std::int32_t, 3>& feet, const world::Marker& wagon) {
    const std::int64_t dx = std::int64_t{feet[0]} - wagon.position[0];
    const std::int64_t dy = std::int64_t{feet[1]} - wagon.position[1];
    return dx * dx + dy * dy <= std::int64_t{quest::kRideReach} * quest::kRideReach &&
           std::abs(feet[2] - wagon.position[2]) <= kCabinHeight;
}

std::array<std::int32_t, 3> acrossTheLine(const std::array<std::int32_t, 3>& feet, const world::Marker& from,
                                          const world::Marker& to) {
    const auto turn = static_cast<std::uint16_t>(to.yaw - from.yaw);
    const std::int64_t c = sim::cosQ15(turn);
    const std::int64_t s = sim::sinQ15(turn);
    const std::int64_t dx = std::int64_t{feet[0]} - from.position[0];
    const std::int64_t dy = std::int64_t{feet[1]} - from.position[1];
    return {to.position[0] + static_cast<std::int32_t>((dx * c - dy * s) / sim::kQ15One),
            to.position[1] + static_cast<std::int32_t>((dx * s + dy * c) / sim::kQ15One), to.position[2]};
}

} // namespace odyssee::server
