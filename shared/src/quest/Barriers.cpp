#include "odyssee/quest/Barriers.hpp"

#include <algorithm>
#include <array>

namespace odyssee::quest {

namespace {

using enum Milestone;

constexpr std::int32_t kMeter = 256;

/// La porte blindée d'un bunker à code.
constexpr BarrierDef vaultDoor(std::string_view cave, Milestone opened) {
    return {cave, {opened}, kMeter / 5, kMeter / 2, 5 * kMeter};
}

constexpr std::array kBarriers = {
    BarrierDef{"grande_porte", {GateOpen}, kMeter / 2, 2 * kMeter, 14 * kMeter},
    BarrierDef{"porte_controle", {BarracksPower, GeneratorsPower, StasisPower}, kMeter / 4, kMeter / 2, 4 * kMeter},
    BarrierDef{"racines_tunnel", {WallDown}, kMeter / 2, kMeter, 6 * kMeter},
    // Assez profonde pour les creux du relief entre deux marqueurs, pas assez pour le bunker qui passe dessous.
    BarrierDef{"muraille", {WallDown}, 5 * kMeter / 2, 14 * kMeter, 60 * kMeter},
    vaultDoor("grotte_02", VaultPlain),
    vaultDoor("grotte_04", VaultHeart),
    vaultDoor("grotte_06", VaultSlope),
    vaultDoor("grotte_08", VaultSnow),
    vaultDoor("butte_02", VaultCity),
};

} // namespace

std::span<const BarrierDef> barrierDefs() {
    return kBarriers;
}

std::vector<sim::Barrier> closedBarriers(std::span<const world::Marker> markers, Milestones done) {
    std::vector<sim::Barrier> closed;
    for (const BarrierDef& def : kBarriers) {
        const world::Marker* before = nullptr;
        for (const world::Marker& marker : markers) {
            if (done.hasAll(def.opens) || marker.kind != world::MarkerKind::Barrier || marker.id != def.id) {
                continue;
            }
            if (before != nullptr) {
                const auto [low, high] = std::minmax(before->position[2], marker.position[2]);
                closed.push_back({{before->position[0], before->position[1]}, {marker.position[0], marker.position[1]},
                                  def.half, low - def.below, high + def.height});
            }
            before = &marker;
        }
    }
    return closed;
}

} // namespace odyssee::quest
