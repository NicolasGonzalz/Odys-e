#pragma once

#include "boss/Boss.hpp"

#include "odyssee/sim/Terrain.hpp"

namespace odyssee::server {

/// Tourne vers le cap `wanted` d'au plus `degreesPerSecond`, pendant un tick. Renvoie l'écart restant
/// (radians, positif).
double turnToward(Sentinel& boss, double wanted, double degreesPerSecond);

/// Avance droit devant pendant un tick, en suivant le sol. Faux (elle n'a pas bougé) si un mur, un
/// rocher ou une pente trop raide l'arrête.
bool stepForward(Sentinel& boss, double metersPerSecond, const sim::Terrain& terrain);

} // namespace odyssee::server
