#pragma once

#include "boss/Boss.hpp"

#include "odyssee/sim/Terrain.hpp"

#include <functional>

namespace odyssee::server {

/// Vrai si l'arène interdit à son corps d'être là, à ce cap, alors qu'il n'y est pas déjà.
using ArenaRule = std::function<bool(const Spot& at, double yaw)>;

/// Tourne vers le cap `wanted` d'au plus `degreesPerSecond`, pendant un tick. Renvoie l'écart restant
/// (radians, positif).
double turnToward(Boss& boss, double wanted, double degreesPerSecond);

/// Avance droit devant pendant un tick, en suivant le sol. Faux (il n'a pas bougé) si un mur, un
/// rocher ou une pente trop raide l'arrête.
bool stepForward(Boss& boss, double metersPerSecond, const sim::Terrain& terrain);

/// Un tick de marche vers `goal` : il tourne, avance, et contourne ce qui le bloque en gardant son côté. Faux s'il est
/// cerné : aucun cap n'est libre.
bool walkToward(Boss& boss, const Spot& goal, double metersPerSecond, double degreesPerSecond,
                const sim::Terrain& terrain, const ArenaRule& leavesArena);

/// Son corps mord dans un mur (il a tourné trop près, un coup l'y a mis) : il s'en dégage un peu à chaque tick.
void makeRoom(Boss& boss, const sim::Terrain& terrain);

/// Combien de points de son pourtour ne tiennent pas en `at`, à ce cap (0 : il a la place).
[[nodiscard]] int crowding(const BossShape& shape, const Spot& at, double yaw, const sim::Terrain& terrain);

} // namespace odyssee::server
