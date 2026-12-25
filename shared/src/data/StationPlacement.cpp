#include "odyssee/data/StationPlacement.hpp"

#include "odyssee/sim/FixedMath.hpp"

#include <algorithm>
#include <cstdlib>

namespace odyssee::data {

namespace {

using Point = std::array<std::int32_t, 3>;

constexpr std::int32_t kGapBefore = 205;  ///< 80 cm entre le joueur et le bord du poste
constexpr std::int32_t kStepUp = 128;     ///< posé au plus 50 cm plus haut que les pieds…
constexpr std::int32_t kStepDown = 205;   ///< … ou 80 cm plus bas
constexpr std::int32_t kMaxTilt = 90;     ///< 35 cm d'écart de sol sous le poste
constexpr std::uint16_t kHalfTurn = 32768;

/// Le point à `along` devant et `side` à droite de `from`, pour un cap `yaw` ; même hauteur.
Point offsetBy(const Point& from, std::uint16_t yaw, std::int32_t along, std::int32_t side) {
    const std::int64_t cos = sim::cosQ15(yaw);
    const std::int64_t sin = sim::sinQ15(yaw);
    const std::int64_t dx = (along * cos - side * sin) / sim::kQ15One;
    const std::int64_t dy = (along * sin + side * cos) / sim::kQ15One;
    return {from[0] + static_cast<std::int32_t>(dx), from[1] + static_cast<std::int32_t>(dy),
            from[2]};
}

/// Vrai si le sol est plat et rien ne gêne, au centre et aux quatre coins du poste.
bool hasRoom(const sim::Terrain& terrain, const PlacedStation& station) {
    const StationSize size = stationSize(station.kind);
    for (const std::int32_t along : {-size.halfDepth, 0, size.halfDepth}) {
        for (const std::int32_t side : {-size.halfWidth, 0, size.halfWidth}) {
            const Point at = offsetBy(station.position, station.yaw, along, side);
            const std::int32_t ground = terrain.groundBelow(at[0], at[1], at[2] + kMaxTilt);
            if (std::abs(std::int64_t{ground} - at[2]) > kMaxTilt ||
                terrain.isSolid(at[0], at[1], at[2] + kMaxTilt, at[2] + size.height + kMaxTilt)) {
                return false;
            }
        }
    }
    return true;
}

bool overlaps(const PlacedStation& a, const PlacedStation& b) {
    const std::int64_t dx = std::int64_t{a.position[0]} - b.position[0];
    const std::int64_t dy = std::int64_t{a.position[1]} - b.position[1];
    const std::int64_t apart =
        std::int64_t{stationSize(a.kind).halfDepth} + stationSize(b.kind).halfDepth;
    return dx * dx + dy * dy < apart * apart &&
           std::abs(std::int64_t{a.position[2]} - b.position[2]) < 512;
}

} // namespace

StationSpot stationSpotBefore(const sim::Terrain& terrain, const Point& feet, std::uint16_t yaw,
                              StationKind kind, std::span<const PlacedStation> others) {
    PlacedStation station{kind, offsetBy(feet, yaw, kGapBefore + stationSize(kind).halfDepth, 0),
                          static_cast<std::uint16_t>(yaw + kHalfTurn)};
    const std::int32_t ground =
        terrain.groundBelow(station.position[0], station.position[1], feet[2] + kStepUp);
    if (ground == sim::kNoGround || ground < feet[2] - kStepDown) {
        return {station, false};
    }
    station.position[2] = ground;
    const bool alone = std::ranges::none_of(
        others, [&](const PlacedStation& other) { return overlaps(station, other); });
    return {station, alone && hasRoom(terrain, station)};
}

void appendStationObstacles(const PlacedStation& station, std::vector<sim::Obstacle>& obstacles) {
    const StationSize size = stationSize(station.kind);
    if (!size.solid) {
        return;
    }
    const std::int32_t aside = std::max(0, size.halfWidth - size.halfDepth);
    for (const std::int32_t side : {-aside, aside}) {
        const Point at = offsetBy(station.position, station.yaw, 0, side);
        obstacles.push_back(
            {at[0], at[1], size.halfDepth, at[2] - 128, at[2] + size.height});
    }
}

} // namespace odyssee::data
