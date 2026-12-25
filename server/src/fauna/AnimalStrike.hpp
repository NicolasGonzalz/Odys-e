#pragma once

#include "boss/WeaponReach.hpp"
#include "fauna/Animal.hpp"

#include "odyssee/data/AttackDef.hpp"

#include <optional>
#include <vector>

namespace odyssee::server {

/// Distance à laquelle ce coup touche l'animal, là où le joueur le voyait ; std::nullopt s'il le manque.
[[nodiscard]] std::optional<double> distanceHit(const Animal& animal, const sim::PlayerState& player,
                                                const data::AttackDef& attack,
                                                const sim::Terrain& terrain);

/// PV perdus : dégâts × (1 − résistance), au moins 1 (docs/COMBAT.md). Les plombs d'un fusil se
/// dispersent avec la distance.
[[nodiscard]] std::int32_t damageTo(const data::CreatureDef& kind, const data::AttackDef& attack,
                                    double distance);

/// Ce que rapporte une carcasse : tout avec une lame ; sans, la moitié de la viande et pas de peau.
[[nodiscard]] std::vector<data::ItemStack> spoilsOf(const data::CreatureDef& kind, bool blade);

} // namespace odyssee::server
