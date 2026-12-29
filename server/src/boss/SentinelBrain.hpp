#pragma once

#include "boss/Boss.hpp"

#include "odyssee/sim/Terrain.hpp"

#include <span>

namespace odyssee::server {

/// Vie de la Sentinelle pour un joueur seul, et ce que chaque joueur de plus lui ajoute.
inline constexpr std::int32_t kSentinelHealth = 800;
inline constexpr std::int32_t kHealthPerExtraPlayer = 500;

/// Une Sentinelle endormie en `home`, tournée vers `yaw` (radians).
[[nodiscard]] Sentinel sleepingSentinel(const Spot& home, double yaw, net::EntityId id);

/// Un tick de décision et de déplacement : elle s'éveille quand on approche, choisit ses attaques,
/// surchauffe toutes les quelques attaques, abandonne quand il n'y a plus personne. Les coups, eux,
/// viennent de sentinelBlows().
void thinkSentinel(Sentinel& boss, std::span<const Fighter> fighters, const sim::Terrain& terrain);

/// Quelqu'un l'a touchée : `player` attire son attention ; elle chancelle ou meurt s'il le faut.
void hurtSentinel(Sentinel& boss, std::int32_t damage, net::PlayerId player);

} // namespace odyssee::server
