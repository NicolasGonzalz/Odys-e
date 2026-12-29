#pragma once

#include <cstddef>
#include <cstdint>
#include <vector>

namespace odyssee::world {

/// Le climat de la carte (section CLIM, docs/WORLD_FORMAT.md) : une grille de points tous les
/// `cell`, avec la température de base et la part de gaz toxique dans l'air. L'heure, la météo et
/// les abris s'y ajoutent côté serveur (server/src/survival/).
struct Climate {
    std::uint32_t columns = 0; ///< points d'ouest en est ; 0 : pas de climat (doux et sain partout)
    std::uint32_t rows = 0;    ///< points du nord au sud
    std::uint32_t cell = 4096; ///< pas de la grille, en 1/256 m
    std::vector<std::int8_t> temperatures; ///< °C, à midi, par beau temps
    std::vector<std::uint8_t> gas;         ///< 0 (air pur) à 100 (mortel)

    [[nodiscard]] bool empty() const { return columns == 0 || rows == 0; }
    [[nodiscard]] std::size_t points() const { return std::size_t{columns} * rows; }

    /// Interpolés entre les quatre points voisins ; hors de la carte, ceux du bord.
    [[nodiscard]] std::int32_t temperatureAt(std::int32_t x, std::int32_t y) const;
    [[nodiscard]] std::int32_t gasAt(std::int32_t x, std::int32_t y) const;
};

/// Sans climat (tests, monde sans carte) : un printemps tranquille.
inline constexpr std::int32_t kMildTemperature = 18;

} // namespace odyssee::world
