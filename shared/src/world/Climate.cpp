#include "odyssee/world/Climate.hpp"

#include <algorithm>

namespace odyssee::world {

namespace {

/// Où tombe une coordonnée dans la grille : le point d'avant, et le reste jusqu'au suivant.
struct GridSpot {
    std::uint32_t index = 0;
    std::int64_t rest = 0;
};

GridSpot spotOf(std::int32_t coordinate, std::uint32_t count, std::uint32_t cell) {
    const std::int64_t last = std::int64_t{count - 1} * cell;
    const std::int64_t inside = std::clamp<std::int64_t>(coordinate, 0, last);
    const auto index = std::min(static_cast<std::uint32_t>(inside / cell), count > 1 ? count - 2 : 0);
    return {index, inside - std::int64_t{index} * cell};
}

template <typename T>
std::int32_t blend(const Climate& climate, const std::vector<T>& values, std::int32_t x, std::int32_t y) {
    const GridSpot east = spotOf(x, climate.columns, climate.cell);
    const GridSpot south = spotOf(y, climate.rows, climate.cell);
    const std::size_t right = climate.columns > 1 ? 1 : 0;
    const std::size_t down = climate.rows > 1 ? climate.columns : 0;
    const std::size_t corner = std::size_t{south.index} * climate.columns + east.index;
    const std::int64_t cell = climate.cell;
    const std::int64_t north = std::int64_t{values[corner]} * (cell - east.rest) +
                               std::int64_t{values[corner + right]} * east.rest;
    const std::int64_t low = std::int64_t{values[corner + down]} * (cell - east.rest) +
                             std::int64_t{values[corner + down + right]} * east.rest;
    return static_cast<std::int32_t>((north * (cell - south.rest) + low * south.rest) / (cell * cell));
}

} // namespace

std::int32_t Climate::temperatureAt(std::int32_t x, std::int32_t y) const {
    return empty() ? kMildTemperature : blend(*this, temperatures, x, y);
}

std::int32_t Climate::gasAt(std::int32_t x, std::int32_t y) const {
    return empty() ? 0 : blend(*this, gas, x, y);
}

} // namespace odyssee::world
