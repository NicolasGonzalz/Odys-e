#pragma once

#include "boss/Boss.hpp"

#include "odyssee/sim/Terrain.hpp"

#include <span>
#include <vector>

namespace odyssee::server {

/// Dégâts de la Sentinelle, en PV (un survivant en a 100) ; docs/BOSS.md, à équilibrer en jouant.
inline constexpr std::uint32_t kBulletDamage = 6;
inline constexpr std::uint32_t kSlamDamage = 50;   ///< sous le bouclier
inline constexpr std::uint32_t kWaveDamage = 25;   ///< par l'onde de choc, sauf si on la saute
inline constexpr std::uint32_t kChargeDamage = 40;

/// Portée de l'onde de choc et sa durée (comme BossFx.shockwave côté client).
inline constexpr double kWaveReach = 14.0;
inline constexpr double kWaveSeconds = 0.9;

/// Les joueurs voient le boss avec un léger retard (interpolation, réseau) : ses coups portent
/// d'autant plus tard, pour qu'un saut fait au bon moment à l'écran soit bon.
inline constexpr std::uint32_t kShownLateTicks = 4;

/// Ce que le mouvement en cours inflige pendant ce tick (rafale, coup de bouclier, charge).
[[nodiscard]] std::vector<Blow> sentinelBlows(Sentinel& boss, std::span<const Fighter> fighters,
                                              const sim::Terrain& terrain);

/// Vrai si le faisceau du balayage est sur ce survivant, à découvert, en ce moment.
[[nodiscard]] bool isInBeam(const Sentinel& boss, const Fighter& fighter,
                            const sim::Terrain& terrain);

} // namespace odyssee::server
