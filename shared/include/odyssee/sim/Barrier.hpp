#pragma once

#include <array>
#include <cstdint>

namespace odyssee::sim {

/// Un mur qui peut disparaître en cours de partie (porte blindée, muraille de la zone 5) : un segment vu de dessus,
/// épais de `half` de chaque côté. On ne peut ni le traverser, ni monter dessus. Unités 1/256 m, entiers seulement.
struct Barrier {
    std::array<std::int32_t, 2> from{};
    std::array<std::int32_t, 2> to{};
    std::int32_t half = 0;
    std::int32_t bottom = 0;
    std::int32_t top = 0;

    /// Vrai si ce point est à moins de `clearance` du mur, vu de dessus.
    [[nodiscard]] bool touches(std::int32_t x, std::int32_t y, std::int32_t clearance) const;

    friend bool operator==(const Barrier&, const Barrier&) = default;
};

} // namespace odyssee::sim
