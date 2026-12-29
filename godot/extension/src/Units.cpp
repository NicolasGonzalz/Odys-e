#include "Units.hpp"

#include "odyssee/net/Quantize.hpp"

#include <cmath>
#include <numbers>

namespace odyssee::godot::units {

namespace {

constexpr double kUnitsPerMeter = net::kPositionUnitsPerMeter;
constexpr double kDegreesPerRadian = 180.0 / std::numbers::pi;

float meters(double units) {
    return static_cast<float>(units / kUnitsPerMeter);
}

std::int32_t unitsOf(float meters) {
    return static_cast<std::int32_t>(std::lround(static_cast<double>(meters) * kUnitsPerMeter));
}

} // namespace

::godot::Vector3 toGodot(const std::array<std::int32_t, 3>& position) {
    return {meters(position[0]), meters(position[2]), meters(position[1])};
}

::godot::Vector3 toGodot(const std::array<double, 3>& position) {
    return {meters(position[0]), meters(position[2]), meters(position[1])};
}

std::array<std::int32_t, 3> fromGodot(const ::godot::Vector3& position) {
    return {unitsOf(position.x), unitsOf(position.z), unitsOf(position.y)};
}

// Cap 0 = vers +x (est). Un nœud Godot regarde vers -Z ; il regarde vers +X à rotation.y = -90°,
// et Godot tourne dans l'autre sens (de -Z vers -X) : rotation.y = -(cap + 90°).
double headingToGodot(double yawDegrees) {
    return -(yawDegrees + 90.0) / kDegreesPerRadian;
}

double headingToGodot(std::uint16_t yaw) {
    return headingToGodot(static_cast<double>(net::dequantizeYaw(yaw)));
}

std::uint16_t headingFromGodot(double radians) {
    return net::quantizeYaw(static_cast<float>(-radians * kDegreesPerRadian - 90.0));
}

double rotationToGodot(std::uint16_t yaw) {
    return -static_cast<double>(net::dequantizeYaw(yaw)) / kDegreesPerRadian;
}

std::int16_t pitchFromGodot(double radians) {
    return net::quantizePitch(static_cast<float>(radians * kDegreesPerRadian));
}

} // namespace odyssee::godot::units
