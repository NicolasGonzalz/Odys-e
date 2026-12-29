#pragma once

#include "odyssee/sim/Terrain.hpp"

#include <array>
#include <cstdint>

namespace odyssee::sim {

/// L'eau de la carte (rivière, lacs, marais) est un seul plan à la hauteur 0 : il y a de l'eau
/// partout où le sol passe dessous.
inline constexpr std::int32_t kWaterLevel = 0;

/// Vrai si un joueur (pieds en `feet`, cap `yaw`) peut puiser de l'eau : il est dedans, ou elle est
/// devant lui à 1,6 m au plus, et pas plus de 2 m plus bas. Même calcul entier des deux côtés.
/// Un pont au-dessus de l'eau et un souterrain plus bas qu'elle ne comptent pas.
[[nodiscard]] bool isWaterAhead(const Terrain& terrain, const std::array<std::int32_t, 3>& feet,
                                std::uint16_t yaw);

} // namespace odyssee::sim
