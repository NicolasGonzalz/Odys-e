#include "survival/Exposure.hpp"

#include "odyssee/sim/Water.hpp"

#include <algorithm>

namespace odyssee::server {

namespace {

constexpr std::int32_t kScale = VitalsTuning::kVitalScale;

constexpr std::int32_t kHead = 2 * 256;       ///< au-dessus de la tête
constexpr std::int32_t kRoofReach = 14 * 256; ///< plus haut, ce n'est plus un toit
constexpr std::int32_t kBuried = 3 * 256;     ///< tant de terre au-dessus : on est dessous

constexpr std::int32_t kUndergroundTemperature = 12;
constexpr std::int32_t kRoofWarmth = 5;
constexpr std::int32_t kFireWarmth = 25;
constexpr std::int32_t kSoakedWarmth = -8;

constexpr std::int32_t kKneeDepth = 140;

constexpr std::int32_t kWarmingPerTick = 100;     ///< de gelé à bien au chaud : 50 s
constexpr std::int32_t kFireWarmingPerTick = 250; ///< 20 s
constexpr std::int32_t kFrozenDamagePerTick = 75; ///< -100 % de vie en ~1 min
constexpr std::int32_t kToxinLeavesPerTick = 100;
constexpr std::int32_t kPoisonDamagePerTick = 150; ///< -100 % de vie en ~30 s

bool isUnderground(const sim::Terrain& terrain, const std::array<std::int32_t, 3>& feet) {
    return terrain.groundHeight(feet[0], feet[1]) > feet[2] + kBuried &&
           terrain.isSolid(feet[0], feet[1], feet[2] + kHead, feet[2] + kRoofReach);
}

} // namespace

Air airAt(const sim::Terrain& terrain, const world::Climate& climate, const Sky& sky,
          const std::array<std::int32_t, 3>& feet) {
    Air air;
    air.sheltered =
        terrain.isSolid(feet[0], feet[1], feet[2] + kHead, feet[2] + kRoofReach);
    air.temperature = climate.temperatureAt(feet[0], feet[1]) + skyWarmth(sky, air.sheltered) +
                      (air.sheltered ? kRoofWarmth : 0);
    air.gas = climate.gasAt(feet[0], feet[1]);
    if (isUnderground(terrain, feet)) {
        air.temperature = std::max(air.temperature, kUndergroundTemperature);
    }
    return air;
}

std::int32_t clothesWarmth(const Inventory& inventory, const data::Catalog& catalog) {
    std::int32_t warmest = 0;
    for (const net::InventorySlot& slot : inventory.slots) {
        if (const data::ItemDef* item = slot.count > 0 ? catalog.item(data::ItemId{slot.item}) : nullptr) {
            warmest = std::max(warmest, std::int32_t{item->warmth});
        }
    }
    return warmest;
}

std::int32_t feltTemperature(const Air& air, const Comfort& comfort) {
    return air.temperature + comfort.clothes + (comfort.byFire ? kFireWarmth : 0) +
           (comfort.soaked ? kSoakedWarmth : 0);
}

bool isSoaked(const Air& air, const std::array<std::int32_t, 3>& feet) {
    return !air.sheltered && feet[2] < sim::kWaterLevel - kKneeDepth;
}

Vitals stepWarmth(Vitals vitals, std::int32_t felt, bool byFire) {
    if (felt >= kComfortable) {
        vitals.warmth = std::min(kScale, vitals.warmth + (byFire ? kFireWarmingPerTick : kWarmingPerTick));
        return vitals;
    }
    vitals.warmth = std::max(0, vitals.warmth - (kComfortable - felt) * 7 / 4);
    if (vitals.warmth == 0) {
        vitals.health = std::max(0, vitals.health - kFrozenDamagePerTick);
    }
    return vitals;
}

Vitals stepToxin(Vitals vitals, std::int32_t gas) {
    const std::int32_t most = gas >= kHarmfulGas ? kScale : (gas > 0 ? kMildToxin : 0);
    if (vitals.toxin > most) {
        vitals.toxin = std::max(most, vitals.toxin - kToxinLeavesPerTick);
        return vitals;
    }
    vitals.toxin = std::min(most, vitals.toxin + std::max(gas > 0 ? 1 : 0, gas * gas / 40));
    if (vitals.toxin == kScale) {
        vitals.health = std::max(0, vitals.health - kPoisonDamagePerTick);
    }
    return vitals;
}

} // namespace odyssee::server
