#include "ItemUse.hpp"

#include <algorithm>

namespace odyssee::server {

namespace {

const data::ItemDef* itemIn(const Inventory& inventory, std::size_t slot,
                            const data::Catalog& catalog) {
    if (slot >= inventory.slots.size() || inventory.slots[slot].count == 0) {
        return nullptr;
    }
    return catalog.item(data::ItemId{inventory.slots[slot].item});
}

std::int32_t refill(std::int32_t value, std::uint8_t percent) {
    constexpr std::int32_t kUnitsPerPercent = VitalsTuning::kVitalScale / 100;
    return std::min(VitalsTuning::kVitalScale, value + percent * kUnitsPerPercent);
}

constexpr std::uint8_t kSipDrink = 10;
constexpr std::uint8_t kSipHurt = 3;

/// Rend malade sans tuer : il reste toujours 1 PV.
std::int32_t sicken(std::int32_t health, std::uint8_t percent) {
    constexpr std::int32_t kUnitsPerPercent = VitalsTuning::kVitalScale / 100;
    return std::max(std::min(health, kUnitsPerHealthPoint), health - percent * kUnitsPerPercent);
}

/// Retire un exemplaire de la case ; un récipient y reste, vide.
void takeOne(net::InventorySlot& cell, const data::ItemDef& item) {
    if (item.leaves) {
        cell = net::InventorySlot{item.leaves->value, 1};
        return;
    }
    cell.count = static_cast<std::uint16_t>(cell.count - 1);
    cell.item = cell.count == 0 ? std::uint16_t{0} : cell.item;
}

} // namespace

std::optional<data::ItemId> heldToolOf(const Inventory& inventory, std::size_t slot,
                                       const data::Catalog& catalog) {
    const data::ItemDef* item = itemIn(inventory, slot, catalog);
    if (item == nullptr || item->category != data::ItemCategory::Tool) {
        return std::nullopt;
    }
    return item->id;
}

bool useItem(Inventory& inventory, std::size_t slot, Vitals& vitals, const data::Catalog& catalog) {
    const data::ItemDef* item = itemIn(inventory, slot, catalog);
    if (item == nullptr || (item->eat == 0 && item->drink == 0 && item->heal == 0)) {
        return false;
    }
    vitals.hunger = refill(vitals.hunger, item->eat);
    vitals.thirst = refill(vitals.thirst, item->drink);
    vitals.health = refill(vitals.health, item->heal);
    vitals.health = sicken(vitals.health, item->hurt);
    takeOne(inventory.slots[slot], *item); // celui de la case tenue, pas un autre
    inventory.changed = true;
    return true;
}

bool fillContainer(Inventory& inventory, std::size_t slot, const data::Catalog& catalog) {
    const data::ItemDef* item = itemIn(inventory, slot, catalog);
    if (item == nullptr || !item->fill) {
        return false;
    }
    inventory.slots[slot] = net::InventorySlot{item->fill->value, 1};
    inventory.changed = true;
    return true;
}

void sipWater(Vitals& vitals) {
    vitals.thirst = refill(vitals.thirst, kSipDrink);
    vitals.health = sicken(vitals.health, kSipHurt);
}

} // namespace odyssee::server
