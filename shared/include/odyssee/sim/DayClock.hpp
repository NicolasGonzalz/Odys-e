#pragma once

#include "odyssee/core/Config.hpp"

#include <cstdint>

namespace odyssee::sim {

/// L'heure du monde (docs/GAMEPLAY.md § 8). Une journée dure 40 minutes de jeu : une heure du monde
/// passe en 100 secondes. Le serveur la fait avancer ; le client la suit entre deux annonces.
inline constexpr std::uint32_t kTicksPerHour = 100 * kTickRate;
inline constexpr std::uint32_t kTicksPerDay = 24 * kTicksPerHour;

inline constexpr std::uint32_t kDawnHour = 6;  ///< il fait jour
inline constexpr std::uint32_t kDuskHour = 21; ///< il fait nuit
inline constexpr std::uint32_t kFirstMorning = 9 * kTicksPerHour; ///< un monde neuf commence là

struct DayClock {
    std::uint32_t tick = kFirstMorning; ///< depuis minuit, 0 à kTicksPerDay - 1
    std::uint32_t day = 1;

    [[nodiscard]] constexpr bool isNight() const {
        return tick < kDawnHour * kTicksPerHour || tick >= kDuskHour * kTicksPerHour;
    }
    friend bool operator==(const DayClock&, const DayClock&) = default;
};

[[nodiscard]] constexpr DayClock next(DayClock clock) {
    ++clock.tick;
    return clock.tick < kTicksPerDay ? clock : DayClock{0, clock.day + 1};
}

/// Le prochain lever du jour : là où mène une nuit de sommeil.
[[nodiscard]] constexpr DayClock nextDawn(const DayClock& clock) {
    constexpr std::uint32_t kDawn = kDawnHour * kTicksPerHour;
    return {kDawn, clock.tick < kDawn ? clock.day : clock.day + 1};
}

} // namespace odyssee::sim
