#pragma once

#include "boss/Boss.hpp"

#include "odyssee/sim/Terrain.hpp"

namespace odyssee::server {

/// Vrai si rien (relief, mur, tronc) n'arrête une ligne droite de `from` à `to`.
[[nodiscard]] bool isClear(const sim::Terrain& terrain, const Spot& from, const Spot& to);

/// Le buste d'un survivant, là où on le vise : plus bas accroupi, donc plus facile à cacher.
[[nodiscard]] Spot chestOf(const Fighter& fighter);

/// Vrai si ce boss peut voir ce survivant (peu importe où il regarde).
[[nodiscard]] bool canSee(const Boss& boss, const Fighter& fighter,
                          const sim::Terrain& terrain);

} // namespace odyssee::server
