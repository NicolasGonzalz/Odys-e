#pragma once

#include "odyssee/net/GameEvents.hpp"
#include "odyssee/sim/DayClock.hpp"

#include <cstdint>

namespace odyssee::server {

/// Le ciel du monde : son heure, et le temps qu'il fait (docs/GAMEPLAY.md § 8). Sauvegardé.
struct Sky {
    sim::DayClock clock;
    net::Weather weather = net::Weather::Clear;
    std::uint32_t weatherTicksLeft = 8 * 60 * kTickRate; ///< un monde neuf commence au beau fixe

    friend bool operator==(const Sky&, const Sky&) = default;
};

/// Un tick : l'heure avance ; quand la météo a fait son temps, une autre est tirée. Le tirage ne
/// dépend que de l'heure et du jour : rejoué, le monde a le même ciel.
[[nodiscard]] Sky stepSky(Sky sky);

/// Ce que l'heure et la météo ajoutent à la température, en °C. `sheltered` : la pluie et le vent ne
/// comptent pas.
[[nodiscard]] std::int32_t skyWarmth(const Sky& sky, bool sheltered);

[[nodiscard]] net::WorldSky toWorldSky(const Sky& sky, bool leap = false);

} // namespace odyssee::server
