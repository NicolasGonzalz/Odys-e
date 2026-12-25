#pragma once

#include "odyssee/net/Quantize.hpp"

#include <array>
#include <cmath>
#include <cstdint>
#include <numbers>

namespace odyssee::server {

/// Un point du monde en mètres (x est, y sud, z haut), pour l'IA des boss. Le serveur est seul à la
/// calculer : pas besoin des entiers de la simulation partagée.
struct Spot {
    double x = 0.0;
    double y = 0.0;
    double z = 0.0;
};

inline constexpr double kDegree = std::numbers::pi / 180.0;

[[nodiscard]] inline Spot toSpot(const std::array<std::int32_t, 3>& position) {
    constexpr double kScale = net::kPositionUnitsPerMeter;
    return {position[0] / kScale, position[1] / kScale, position[2] / kScale};
}

[[nodiscard]] inline std::array<std::int32_t, 3> toUnits(const Spot& spot) {
    constexpr double kScale = net::kPositionUnitsPerMeter;
    return {static_cast<std::int32_t>(std::lround(spot.x * kScale)),
            static_cast<std::int32_t>(std::lround(spot.y * kScale)),
            static_cast<std::int32_t>(std::lround(spot.z * kScale))};
}

[[nodiscard]] inline double flatDistance(const Spot& a, const Spot& b) {
    return std::hypot(b.x - a.x, b.y - a.y);
}

/// Cap de `from` vers `to`, en radians (de +x vers +y, comme net::quantizeYaw).
[[nodiscard]] inline double headingTo(const Spot& from, const Spot& to) {
    return std::atan2(to.y - from.y, to.x - from.x);
}

/// Écart d'angle le plus court de `from` vers `to`, dans [-π, π] ; positif : vers la droite.
[[nodiscard]] inline double turnBetween(double from, double to) {
    return std::remainder(to - from, 2.0 * std::numbers::pi);
}

/// `spot` déplacé de `ahead` mètres vers le cap `yaw`, et de `right` mètres sur sa droite.
[[nodiscard]] inline Spot moved(const Spot& spot, double yaw, double ahead, double right = 0.0) {
    return {spot.x + ahead * std::cos(yaw) - right * std::sin(yaw),
            spot.y + ahead * std::sin(yaw) + right * std::cos(yaw), spot.z};
}

[[nodiscard]] inline std::uint16_t toYawUnits(double yaw) {
    return net::quantizeYaw(static_cast<float>(yaw / kDegree));
}

} // namespace odyssee::server
