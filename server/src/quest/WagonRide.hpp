#pragma once

#include "odyssee/net/ControlMessages.hpp"
#include "odyssee/quest/Mechanism.hpp"
#include "odyssee/world/WorldFile.hpp"

#include <array>
#include <cstdint>
#include <vector>

namespace odyssee::server {

/// Un wagon en route : ses passagers sont fixés au départ, et arrivent tous ensemble.
struct WagonRide {
    std::uint8_t mechanism = 0;
    std::vector<net::PlayerId> riders;
    std::uint32_t ticksLeft = quest::kRideTicks;
};

/// Ces pieds sont-ils dans le wagon de ce marqueur ?
[[nodiscard]] bool isAboard(const std::array<std::int32_t, 3>& feet, const world::Marker& wagon);

/// La même place dans l'autre wagon, qui n'est pas forcément tourné pareil.
[[nodiscard]] std::array<std::int32_t, 3> acrossTheLine(const std::array<std::int32_t, 3>& feet,
                                                        const world::Marker& from, const world::Marker& to);

} // namespace odyssee::server
