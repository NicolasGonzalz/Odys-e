#pragma once

#include "Inventory.hpp"
#include "Vitals.hpp"
#include "sky/Sky.hpp"
#include "survival/GasMask.hpp"

#include "odyssee/data/Catalog.hpp"
#include "odyssee/sim/Terrain.hpp"
#include "odyssee/world/Climate.hpp"

#include <array>
#include <cstdint>

namespace odyssee::server {

/// L'air autour d'un joueur (docs/GAMEPLAY.md § 8).
struct Air {
    std::int32_t temperature = world::kMildTemperature; ///< °C, avant ses vêtements et le feu
    std::int32_t gas = 0;                               ///< 0 à 100
    bool sheltered = false;                             ///< sous un toit, ou sous terre
};

/// Composant : ce qu'un joueur subit de l'air, au dernier tick.
struct Exposure {
    GasMask mask;
    std::int32_t felt = world::kMildTemperature; ///< température ressentie, en °C
    std::int32_t breathed = 0;                   ///< gaz respiré, 0 si le masque l'arrête
    bool sheltered = false;
};

/// L'air à l'endroit `feet` : le climat de la carte, le ciel, et l'abri. Un toit coupe la pluie et le
/// vent ; sous terre, il fait doux et le gaz ne descend pas.
[[nodiscard]] Air airAt(const sim::Terrain& terrain, const world::Climate& climate, const Sky& sky,
                        const std::array<std::int32_t, 3>& feet);

/// Les degrés que rendent les vêtements du sac : le plus chaud seulement, on n'en porte qu'un.
[[nodiscard]] std::int32_t clothesWarmth(const Inventory& inventory, const data::Catalog& catalog);

/// Ce qui rend le froid plus supportable, ou pire.
struct Comfort {
    std::int32_t clothes = 0;
    bool byFire = false; ///< près d'un feu ou d'une forge
    bool soaked = false; ///< dans l'eau
};

/// La température qu'il ressent.
[[nodiscard]] std::int32_t feltTemperature(const Air& air, const Comfort& comfort);

/// De l'eau jusqu'aux genoux, à ciel ouvert (une cave plus basse que la rivière est au sec).
[[nodiscard]] bool isSoaked(const Air& air, const std::array<std::int32_t, 3>& feet);

/// Un tick de chaleur : sous kComfortable, le corps se refroidit d'autant plus vite qu'il fait froid ;
/// au-dessus, il se réchauffe. Gelé, la vie baisse.
inline constexpr std::int32_t kComfortable = 8;
[[nodiscard]] Vitals stepWarmth(Vitals vitals, std::int32_t felt, bool byFire);

/// Un tick de `gas` respiré. Peu de gaz : le poison monte jusqu'à kMildToxin, sans blesser. Beaucoup :
/// jusqu'au bout, et la vie baisse. À l'air pur, il s'en va.
inline constexpr std::int32_t kHarmfulGas = 40;
inline constexpr std::int32_t kMildToxin = 45'000;
[[nodiscard]] Vitals stepToxin(Vitals vitals, std::int32_t gas);

} // namespace odyssee::server
