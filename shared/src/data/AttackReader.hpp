#pragma once

// Lecture interne du coup d'un objet (clés damage, damage_type, reach, cooldown, pellets, ammo
// d'un bloc « [item …] », docs/DATA_FORMAT.md).

#include "odyssee/data/DataError.hpp"
#include "odyssee/data/DataText.hpp"
#include "odyssee/data/ItemDef.hpp"

#include <array>
#include <optional>
#include <string_view>

namespace odyssee::data {

/// Clés du coup, à admettre dans un bloc d'objet.
inline constexpr std::array<std::string_view, 8> kAttackKeys{"damage", "reach",   "cooldown",
                                                            "damage_type", "pellets", "ammo",
                                                            "magazine", "reload"};

/// Remplit `item.attack` si le bloc décrit un coup. La munition (`ammo`) est un autre objet,
/// peut-être défini plus loin : sa ligne est rendue dans `ammo`, à résoudre une fois tout lu.
[[nodiscard]] std::optional<DataError> readAttack(const DataBlock& block, std::string_view file,
                                                  ItemDef& item, const DataField*& ammo);

} // namespace odyssee::data
