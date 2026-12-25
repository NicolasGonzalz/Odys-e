#include "boss/WeaponReach.hpp"

#include "boss/Sight.hpp"

#include <algorithm>
#include <cmath>

namespace odyssee::server {

namespace {

constexpr double kMeleeCone = 55.0;
constexpr double kMeleeHeight = 3.5; ///< écart de hauteur au plus, au corps à corps
constexpr double kEyes = 1.6;
constexpr double kCrouchedEyes = 1.0;

std::optional<double> distanceReached(const HitBody& body, const sim::PlayerState& player,
                                      double reach) {
    const Spot feet = toSpot(player.position);
    const double distance = flatDistance(feet, body.at);
    if (distance > reach + body.radius || std::abs(feet.z - body.at.z) > kMeleeHeight) {
        return std::nullopt;
    }
    const double look = net::dequantizeYaw(player.yaw) * kDegree;
    const double off = std::abs(turnBetween(look, headingTo(feet, body.at)));
    const bool inFront = off < kMeleeCone * kDegree || distance < 0.5;
    return inFront ? std::optional(distance) : std::nullopt;
}

/// La ligne du regard croise le cylindre, à portée et sans mur devant.
std::optional<double> distanceShot(const HitBody& body, const sim::PlayerState& player, double reach,
                                   const sim::Terrain& terrain) {
    Spot eyes = toSpot(player.position);
    eyes.z += player.has(sim::kCrouched) ? kCrouchedEyes : kEyes;
    const double look = net::dequantizeYaw(player.yaw) * kDegree;
    const double off = turnBetween(look, headingTo(eyes, body.at));
    const double distance = flatDistance(eyes, body.at);
    const bool inLine = std::cos(off) > 0.0 && std::abs(std::sin(off)) * distance < body.radius;
    const double away = std::max(0.0, distance - body.radius);
    if (!inLine || away > reach) {
        return std::nullopt;
    }
    // Vu d'en haut, le regard peut entrer au-dessus du corps et le toucher un peu plus loin.
    const double slope = std::tan(net::dequantizePitch(player.pitch) * kDegree);
    const double enters = eyes.z + slope * away;
    const double leaves = eyes.z + slope * (distance + body.radius);
    const double top = body.at.z + body.height;
    if (std::max(enters, leaves) < body.at.z || std::min(enters, leaves) > top) {
        return std::nullopt;
    }
    Spot hit = moved(eyes, look, away);
    hit.z = std::clamp(enters, body.at.z + body.height * 0.3, top);
    return isClear(terrain, eyes, hit) ? std::optional(away) : std::nullopt;
}

} // namespace

std::optional<double> distanceHit(const HitBody& body, const sim::PlayerState& player,
                                  const data::AttackDef& attack, const sim::Terrain& terrain) {
    const double reach = attack.reachCm / 100.0;
    return attack.ammo ? distanceShot(body, player, reach, terrain)
                       : distanceReached(body, player, reach);
}

} // namespace odyssee::server
