#include "odyssee/data/AttackDef.hpp"

#include <array>
#include <cstddef>

namespace odyssee::data {

namespace {

/// Noms des types dans les fichiers, dans l'ordre de l'énumération.
constexpr std::array<std::string_view, 4> kDamageTypeNames{"blunt", "slash", "pierce", "bullet"};

} // namespace

std::optional<DamageType> parseDamageType(std::string_view text) {
    for (std::size_t i = 0; i < kDamageTypeNames.size(); ++i) {
        if (kDamageTypeNames[i] == text) {
            return static_cast<DamageType>(i);
        }
    }
    return std::nullopt;
}

std::string_view damageTypeName(DamageType type) {
    const auto index = static_cast<std::size_t>(type);
    return index < kDamageTypeNames.size() ? kDamageTypeNames[index] : std::string_view{};
}

} // namespace odyssee::data
