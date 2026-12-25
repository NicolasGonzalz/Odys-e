#pragma once

#include "boss/Brawler.hpp"

#include "odyssee/sim/Terrain.hpp"

#include <span>

namespace odyssee::server {

/// Un tick de décision et de déplacement, d'après sa fiche : il s'éveille quand on approche, choisit ses
/// attaques selon la distance, s'ouvre toutes les quelques attaques (ou quand sa charge finit dans un mur),
/// abandonne quand il n'y a plus personne. Les coups, eux, viennent de brawlerBlows().
void thinkBrawler(Brawler& boss, std::span<const Fighter> fighters, const sim::Terrain& terrain);

/// Quelqu'un l'a touché : il chancelle, s'ouvre si son attaque avorte, ou meurt.
void hurtBrawler(Brawler& boss, std::int32_t damage, net::PlayerId player);

} // namespace odyssee::server
