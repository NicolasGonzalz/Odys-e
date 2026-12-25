#include "odyssee/sim/Water.hpp"

#include "odyssee/sim/FixedMath.hpp"

namespace odyssee::sim {

namespace {

constexpr std::array<std::int32_t, 3> kProbes{0, 205, 410}; ///< devant les pieds, jusqu'à 1,6 m
constexpr std::int32_t kShallowest = 26;    ///< 10 cm d'eau au moins
constexpr std::int32_t kDeepest = 100 * 256; ///< au-delà : un trou dans la carte, pas de l'eau
constexpr std::int32_t kHighestBank = 512;  ///< 2 m au-dessus de l'eau
constexpr std::int32_t kStepUp = 256;

bool isFlooded(std::int32_t ground) {
    return ground < kWaterLevel - kShallowest && ground > kWaterLevel - kDeepest;
}

} // namespace

bool isWaterAhead(const Terrain& terrain, const std::array<std::int32_t, 3>& feet,
                  std::uint16_t yaw) {
    if (feet[2] > kWaterLevel + kHighestBank) {
        return false;
    }
    for (const std::int64_t along : kProbes) {
        const auto x = feet[0] + static_cast<std::int32_t>(along * cosQ15(yaw) / kQ15One);
        const auto y = feet[1] + static_cast<std::int32_t>(along * sinQ15(yaw) / kQ15One);
        if (isFlooded(terrain.groundHeight(x, y)) &&
            isFlooded(terrain.groundBelow(x, y, feet[2] + kStepUp))) {
            return true;
        }
    }
    return false;
}

} // namespace odyssee::sim
