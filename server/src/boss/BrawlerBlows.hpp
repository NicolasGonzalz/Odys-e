#pragma once

#include "boss/Brawler.hpp"

#include "odyssee/sim/Terrain.hpp"

#include <span>
#include <vector>

namespace odyssee::server {

/// Ce que le mouvement en cours inflige pendant ce tick, d'après sa fiche. Comme ceux de la Sentinelle, les
/// coups portent un peu en retard : à l'instant où les joueurs les voient (kShownLateTicks).
[[nodiscard]] std::vector<Blow> brawlerBlows(Brawler& boss, std::span<const Fighter> fighters,
                                             const sim::Terrain& terrain);

} // namespace odyssee::server
