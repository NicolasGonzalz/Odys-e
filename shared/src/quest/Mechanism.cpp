#include "odyssee/quest/Mechanism.hpp"

#include <algorithm>
#include <cstdlib>

namespace odyssee::quest {

namespace {

using enum Milestone;

constexpr Milestones kShards{CityShard, MarshShard, SnowShard};
constexpr Milestones kWings{BarracksPower, GeneratorsPower, StasisPower};

/// Un bunker à code, du nom de sa grotte.
constexpr Mechanism vault(std::string_view cave, Milestone opened, std::uint16_t code) {
    return Mechanism{cave, MechanismKind::Keypad, opened, {}, {}, {}, code};
}

constexpr std::array kMechanisms = {
    Mechanism{"gardien_recrutement", MechanismKind::Relic, CityShard, {}},
    Mechanism{"mere_des_marais", MechanismKind::Relic, MarshShard, {}},
    Mechanism{"sentinelle_portes", MechanismKind::Relic, SnowShard, {}},
    Mechanism{"gate_key", MechanismKind::Craft, GateKey, kShards},
    Mechanism{"abri_disjoncteur", MechanismKind::Switch, ShelterPower, {}, {{{"rope", 1}, {"wood_log", 4}}}},
    Mechanism{"grande_porte_socle", MechanismKind::Switch, GateOpen, {GateKey}},
    Mechanism{"bunker_casernes", MechanismKind::Switch, BarracksPower, {GateOpen}},
    Mechanism{"bunker_generateurs", MechanismKind::Switch, GeneratorsPower, {GateOpen}},
    Mechanism{"bunker_stase", MechanismKind::Switch, StasisPower, {GateOpen}},
    Mechanism{"bunker_levier", MechanismKind::Switch, WallDown, kWings},
    Mechanism{"wagon_quai", MechanismKind::Ride, GateOpen, {GateOpen}, {}, "wagon_coeur"},
    Mechanism{"wagon_coeur", MechanismKind::Ride, GateOpen, {GateOpen}, {}, "wagon_quai"},
    vault("grotte_02", VaultPlain, 4172),
    vault("grotte_04", VaultHeart, 1409),
    vault("grotte_06", VaultSlope, 8036),
    vault("grotte_08", VaultSnow, 2958),
    vault("butte_02", VaultCity, 6315),
};

} // namespace

std::span<const Mechanism> mechanisms() {
    return kMechanisms;
}

const Mechanism* mechanismAt(std::size_t rank) {
    return rank < kMechanisms.size() ? &kMechanisms[rank] : nullptr;
}

std::optional<std::uint8_t> mechanismOf(std::string_view id) {
    const auto found = std::ranges::find(kMechanisms, id, &Mechanism::id);
    if (found == kMechanisms.end()) {
        return std::nullopt;
    }
    return static_cast<std::uint8_t>(found - kMechanisms.begin());
}

Milestones needsOf(Milestone step) {
    const auto found = std::ranges::find(kMechanisms, step, &Mechanism::grants);
    return found == kMechanisms.end() ? Milestones{} : found->needs;
}

bool isWithinUse(const std::array<std::int32_t, 3>& feet, const std::array<std::int32_t, 3>& place) {
    const std::int64_t dx = std::int64_t{feet[0]} - place[0];
    const std::int64_t dy = std::int64_t{feet[1]} - place[1];
    return dx * dx + dy * dy <= std::int64_t{kUseReach} * kUseReach &&
           std::abs(std::int64_t{feet[2]} - place[2]) <= kUseHeight;
}

} // namespace odyssee::quest
