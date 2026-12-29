#pragma once

#include <array>
#include <cstdint>

namespace odyssee::sim {

/// Une arène de boss fermée (docs/BOSS.md) : on y entre, on n'en sort pas. Un disque, ou une boîte tournée
/// vers `yaw` quand `halfWidth` n'est pas nul. Unités 1/256 m ; entiers seulement, comme toute la simulation.
struct Enclosure {
    std::int32_t x = 0;
    std::int32_t y = 0;
    std::int32_t bottom = 0;
    std::int32_t top = 0;
    std::uint16_t yaw = 0;       ///< cap de sa longueur (net::quantizeYaw)
    std::int32_t halfLength = 0; ///< rayon du disque, ou demi-longueur de la boîte
    std::int32_t halfWidth = 0;  ///< 0 : un disque

    /// Vrai si ce point est dedans, vu de dessus.
    [[nodiscard]] bool covers(std::int32_t atX, std::int32_t atY) const;
    /// Vrai si ces pieds sont dedans, étage compris (au-dessus d'une cave, on n'y est pas).
    [[nodiscard]] bool holds(const std::array<std::int32_t, 3>& feet) const;

    friend bool operator==(const Enclosure&, const Enclosure&) = default;
};

} // namespace odyssee::sim
