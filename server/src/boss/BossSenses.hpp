#pragma once

#include "boss/Boss.hpp"

#include "odyssee/sim/Terrain.hpp"

#include <optional>
#include <span>

namespace odyssee::server {

/// Ce joueur, s'il est toujours dans le combat.
[[nodiscard]] const Fighter* find(std::span<const Fighter> fighters, std::optional<net::PlayerId> id);

/// Retient où est sa cible, ou depuis quand il ne la voit plus.
void watchTarget(Boss& boss, std::span<const Fighter> fighters, const sim::Terrain& terrain);

/// Choisit qui viser parmi ceux qu'il voit : le plus proche a le plus de chances, mais il change, pour que
/// personne ne soit tranquille en coop. Personne en vue : il garde la dernière position connue.
void lookForTarget(Boss& boss, std::span<const Fighter> fighters, const sim::Terrain& terrain);

/// Quelqu'un est assez près, sur le même étage, pour le réveiller.
[[nodiscard]] bool isDisturbed(const Boss& boss, std::span<const Fighter> fighters, double wakeDistance);

/// Plus personne à moins de `radius` de chez lui.
[[nodiscard]] bool isAlone(const Boss& boss, std::span<const Fighter> fighters, double radius);

} // namespace odyssee::server
