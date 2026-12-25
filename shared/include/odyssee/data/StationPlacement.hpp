#pragma once

#include "odyssee/data/StationKind.hpp"
#include "odyssee/sim/ObstacleTerrain.hpp"
#include "odyssee/sim/Terrain.hpp"

#include <array>
#include <cstdint>
#include <span>
#include <vector>

namespace odyssee::data {

/// Un poste posé : sa sorte, le centre de sa base (1/256 m) et son cap (net::quantizeYaw).
struct PlacedStation {
    StationKind kind = StationKind::Workbench;
    std::array<std::int32_t, 3> position{};
    std::uint16_t yaw = 0;

    friend bool operator==(const PlacedStation&, const PlacedStation&) = default;
};

/// Où un joueur poserait un poste, et s'il y tient.
struct StationSpot {
    PlacedStation station;
    bool fits = false;
};

/// La place d'un poste devant un joueur (pieds en `feet`, cap `yaw`), tourné vers lui. Il y tient
/// si le sol est assez plat, libre, et loin des postes `others`. Même calcul entier des deux
/// côtés : le client montre l'aperçu, le serveur tranche. `terrain` contient déjà les obstacles.
[[nodiscard]] StationSpot stationSpotBefore(const sim::Terrain& terrain,
                                            const std::array<std::int32_t, 3>& feet,
                                            std::uint16_t yaw, StationKind kind,
                                            std::span<const PlacedStation> others);

/// Ajoute à `obstacles` les volumes sur lesquels on bute : des cylindres côte à côte dans sa
/// largeur. Rien pour un feu de camp ou un sac de couchage.
void appendStationObstacles(const PlacedStation& station, std::vector<sim::Obstacle>& obstacles);

} // namespace odyssee::data
