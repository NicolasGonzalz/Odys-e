#pragma once

#include "fauna/Animal.hpp"

namespace odyssee::server {

/// Tourne vers le cap `wanted` d'au plus `degreesPerSecond`, pendant un tick. Renvoie l'écart restant
/// (radians, positif).
double turnAnimal(Animal& animal, double wanted, double degreesPerSecond);

/// Avance vers le cap `wanted` en suivant le sol, et contourne ce qui gêne (tronc, mur, eau, falaise).
/// Faux s'il n'a pas trouvé de passage.
bool walkToward(Animal& animal, double wanted, double metersPerSecond, const sim::Terrain& terrain);

/// Le sol sous un point, cherché d'un peu plus haut ; faux dans l'eau.
[[nodiscard]] double groundUnder(const Spot& spot, const sim::Terrain& terrain);
[[nodiscard]] bool isDry(const Spot& spot, const sim::Terrain& terrain);

/// Vole vers `goal` (z compris) à cette vitesse, sans descendre sous le sol ni les toits.
void flyToward(Animal& bird, const Spot& goal, double metersPerSecond, const sim::Terrain& terrain);

} // namespace odyssee::server
