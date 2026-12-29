#pragma once

#include "odyssee/data/ResourceDef.hpp"
#include "odyssee/sim/ObstacleTerrain.hpp"

#include <array>
#include <cstdint>
#include <optional>

namespace odyssee::data {

/// Le volume qui arrête le joueur devant une ressource pleine (tronc d'arbre, rocher, filon,
/// caisse), posée en `base` (1/256 m, sa base au sol). Rien pour ce qu'on traverse ou enjambe
/// (buisson, caillou, bûche). Mêmes valeurs côté serveur et côté prédiction du client.
[[nodiscard]] std::optional<sim::Obstacle>
resourceObstacle(ResourceShape shape, const std::array<std::int32_t, 3>& base);

} // namespace odyssee::data
