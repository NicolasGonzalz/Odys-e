#pragma once

#include "boss/Spot.hpp"

#include "odyssee/data/AttackDef.hpp"
#include "odyssee/sim/Movement.hpp"
#include "odyssee/sim/Terrain.hpp"

#include <optional>

namespace odyssee::server {

/// Ce qu'un coup peut toucher : un cylindre posé en `at`.
struct HitBody {
    Spot at;
    double radius = 0.0;
    double height = 0.0;
};

/// Distance (m) à laquelle le coup d'un joueur touche ce corps ; std::nullopt s'il le manque. Au corps à
/// corps : à portée et devant lui. À distance : sur la ligne de son regard, sans mur devant.
[[nodiscard]] std::optional<double> distanceHit(const HitBody& body, const sim::PlayerState& player,
                                                const data::AttackDef& attack,
                                                const sim::Terrain& terrain);

} // namespace odyssee::server
