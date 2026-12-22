// Conversions entre les unités de la simulation et celles de Godot.
//
// Simulation : 1/256 m, x vers l'est, y vers le sud, z vers le haut ; cap de +x vers +y.
// Godot : mètres, X vers l'est, Y vers le haut, Z vers le sud ; une caméra regarde vers -Z.
#pragma once

#include <godot_cpp/variant/vector3.hpp>

#include <array>
#include <cstdint>

namespace odyssee::godot::units {

[[nodiscard]] ::godot::Vector3 toGodot(const std::array<std::int32_t, 3>& position);
[[nodiscard]] ::godot::Vector3 toGodot(const std::array<double, 3>& position);
[[nodiscard]] std::array<std::int32_t, 3> fromGodot(const ::godot::Vector3& position);

/// Cap de la simulation → `rotation.y` d'un nœud qui regarde vers -Z (caméra, personnage).
[[nodiscard]] double headingToGodot(double yawDegrees);
[[nodiscard]] double headingToGodot(std::uint16_t yaw);

/// `rotation.y` d'un nœud qui regarde vers -Z → cap quantifié de la simulation.
[[nodiscard]] std::uint16_t headingFromGodot(double radians);

/// Rotation d'un volume (ses axes locaux) : `rotation.y` d'un nœud Godot.
[[nodiscard]] double rotationToGodot(std::uint16_t yaw);

/// `rotation.x` de la caméra (positif vers le haut) → inclinaison quantifiée.
[[nodiscard]] std::int16_t pitchFromGodot(double radians);

} // namespace odyssee::godot::units
