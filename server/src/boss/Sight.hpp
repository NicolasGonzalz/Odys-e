#pragma once

#include "boss/Boss.hpp"

#include "odyssee/sim/Terrain.hpp"

namespace odyssee::server {

/// Vrai si rien (relief, mur, tronc) n'arrête une ligne droite de `from` à `to`.
[[nodiscard]] bool isClear(const sim::Terrain& terrain, const Spot& from, const Spot& to);

/// Le buste d'un survivant, là où on le vise : plus bas accroupi, donc plus facile à cacher.
[[nodiscard]] Spot chestOf(const Fighter& fighter);

/// Hauteur de l'œil et de la bouche du canon de la Sentinelle, au-dessus de ses pieds.
inline constexpr double kEyeHeight = 7.2;
inline constexpr double kMuzzleHeight = 5.0;

/// Vrai si la Sentinelle peut voir ce survivant (peu importe où elle regarde).
[[nodiscard]] bool canSee(const Sentinel& boss, const Fighter& fighter,
                          const sim::Terrain& terrain);

} // namespace odyssee::server
