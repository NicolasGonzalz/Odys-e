#include "odyssee/data/StationKind.hpp"

#include <algorithm>
#include <array>

namespace odyssee::data {

namespace {

struct StationRow {
    StationKind kind;
    std::string_view itemKey;
    StationSize size;
    std::size_t chestSlots;
};

constexpr std::array<StationRow, 8> kStations{{
    {StationKind::CartographyTable, "cartography_table", {210, 107, 220, true}, 0},
    {StationKind::Workbench, "workbench", {189, 126, 220, true}, 0},
    {StationKind::Forge, "forge", {313, 154, 512, true}, 0},
    {StationKind::Campfire, "campfire", {140, 130, 60, false}, 0},
    {StationKind::Chest, "chest", {107, 77, 149, true}, 15},
    {StationKind::MetalChest, "metal_chest", {135, 77, 171, true}, kMaxChestSlots},
    {StationKind::SleepingBag, "sleeping_bag", {236, 98, 60, false}, 0},
    {StationKind::Terminal, "terminal", {123, 123, 411, true}, 0},
}};

const StationRow& rowOf(StationKind kind) {
    return kStations[static_cast<std::size_t>(kind) - 1]; // rangés dans l'ordre des valeurs
}

} // namespace

std::optional<StationKind> stationKindFrom(std::uint8_t value) {
    return value >= 1 && value <= kStations.size()
               ? std::optional(static_cast<StationKind>(value))
               : std::nullopt;
}

std::optional<StationKind> stationKindOf(std::string_view itemKey) {
    const auto row = std::ranges::find(kStations, itemKey, &StationRow::itemKey);
    return row != kStations.end() ? std::optional(row->kind) : std::nullopt;
}

std::string_view stationItemKey(StationKind kind) {
    return rowOf(kind).itemKey;
}

StationSize stationSize(StationKind kind) {
    return rowOf(kind).size;
}

std::size_t chestSlotsOf(StationKind kind) {
    return rowOf(kind).chestSlots;
}

std::optional<StationKind> stationKindFor(Station station) {
    switch (station) {
    case Station::Hand:
        break;
    case Station::Workbench:
        return StationKind::Workbench;
    case Station::Forge:
        return StationKind::Forge;
    case Station::Campfire:
        return StationKind::Campfire;
    }
    return std::nullopt;
}

} // namespace odyssee::data
