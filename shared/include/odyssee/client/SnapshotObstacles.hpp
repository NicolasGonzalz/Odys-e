#pragma once

#include "odyssee/data/ResourceCatalog.hpp"
#include "odyssee/net/GameMessages.hpp"
#include "odyssee/sim/ObstacleTerrain.hpp"

#include <vector>

namespace odyssee::client {

/// Les obstacles que le client voit dans un snapshot : les ressources pleines (arbres, rochers,
/// filons, caisses) de sa zone d'intérêt, comme le serveur les met dans sa simulation
/// (server::ResourceField::obstacles). La prédiction bute ainsi sur les mêmes troncs.
[[nodiscard]] std::vector<sim::Obstacle> snapshotObstacles(const net::Snapshot& snapshot,
                                                           const data::ResourceCatalog& types);

} // namespace odyssee::client
