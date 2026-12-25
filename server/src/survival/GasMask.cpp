#include "survival/GasMask.hpp"

#include <algorithm>

namespace odyssee::server {

namespace {

/// Usure par tick, pour 100 de gaz : une cartouche tient 3 min au plus près, 12 min en bordure.
constexpr std::int32_t kWearPerTick = 28;

template <typename Wanted>
net::InventorySlot* findSlot(Inventory& inventory, const data::Catalog& catalog, Wanted wanted) {
    const auto found = std::ranges::find_if(inventory.slots, [&](const net::InventorySlot& slot) {
        const data::ItemDef* item = slot.count > 0 ? catalog.item(data::ItemId{slot.item}) : nullptr;
        return item != nullptr && wanted(*item);
    });
    return found == inventory.slots.end() ? nullptr : &*found;
}

bool ownsMask(const Inventory& inventory, const data::Catalog& catalog) {
    return std::ranges::any_of(inventory.slots, [&](const net::InventorySlot& slot) {
        const data::ItemDef* item = slot.count > 0 ? catalog.item(data::ItemId{slot.item}) : nullptr;
        return item != nullptr && item->mask;
    });
}

/// Visse une cartouche du sac ; faux s'il n'y en a plus.
bool changeFilter(GasMask& mask, Inventory& inventory, const data::Catalog& catalog) {
    net::InventorySlot* slot =
        findSlot(inventory, catalog, [](const data::ItemDef& item) { return item.filter > 0; });
    if (slot == nullptr) {
        return false;
    }
    mask.filter = catalog.item(data::ItemId{slot->item})->filter * (VitalsTuning::kVitalScale / 100);
    slot->count = static_cast<std::uint16_t>(slot->count - 1);
    slot->item = slot->count == 0 ? std::uint16_t{0} : slot->item;
    inventory.changed = true;
    return true;
}

} // namespace

void toggleMask(GasMask& mask, const Inventory& inventory, const data::Catalog& catalog) {
    mask.worn = !mask.worn && ownsMask(inventory, catalog);
}

std::int32_t breatheThrough(GasMask& mask, Inventory& inventory, const data::Catalog& catalog,
                            std::int32_t gas) {
    if (mask.worn && !ownsMask(inventory, catalog)) {
        mask.worn = false; // jeté, ou rangé dans un coffre
    }
    if (!mask.worn || gas <= 0) {
        return gas;
    }
    if (mask.filter == 0 && !changeFilter(mask, inventory, catalog)) {
        return gas;
    }
    mask.filter = std::max(0, mask.filter - std::max(1, kWearPerTick * gas / 100));
    return 0;
}

} // namespace odyssee::server
