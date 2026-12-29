#include "odyssee/quest/Milestone.hpp"

#include <algorithm>
#include <array>

namespace odyssee::quest {

namespace {

/// Dans l'ordre des valeurs. Ne plus les changer : elles sont dans les sauvegardes.
constexpr std::array<std::string_view, kMilestoneCount> kKeys = {
    "shelter_power", "city_shard",     "marsh_shard",      "snow_shard",   "gate_key",
    "gate_open",     "barracks_power", "generators_power", "stasis_power", "wall_down",
    "vault_plain",   "vault_heart",    "vault_slope",      "vault_snow",   "vault_city"};

} // namespace

std::string_view keyOf(Milestone step) {
    return kKeys[static_cast<std::size_t>(step)];
}

std::optional<Milestone> milestoneFrom(std::string_view key) {
    const auto found = std::ranges::find(kKeys, key);
    if (found == kKeys.end()) {
        return std::nullopt;
    }
    return static_cast<Milestone>(found - kKeys.begin());
}

} // namespace odyssee::quest
