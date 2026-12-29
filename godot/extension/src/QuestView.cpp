#include "QuestView.hpp"

#include "TextConvert.hpp"
#include "Units.hpp"

#include "odyssee/quest/Mechanism.hpp"

#include <godot_cpp/variant/dictionary.hpp>
#include <godot_cpp/variant/variant.hpp>

namespace odyssee::godot {

using ::godot::Array;
using ::godot::Dictionary;
using ::godot::PackedStringArray;

PackedStringArray keysOf(quest::Milestones steps) {
    PackedStringArray keys;
    for (std::size_t i = 0; i < quest::kMilestoneCount; ++i) {
        const auto step = static_cast<quest::Milestone>(i);
        if (steps.has(step)) {
            keys.push_back(toGodot(quest::keyOf(step)));
        }
    }
    return keys;
}

namespace {

/// Ce qu'il prend dans le sac : objet (clé) -> nombre.
Dictionary costsOf(const quest::Mechanism& mechanism) {
    Dictionary costs;
    for (const quest::Cost& cost : mechanism.costs) {
        if (cost.count > 0) {
            costs[toGodot(cost.item)] = static_cast<int>(cost.count);
        }
    }
    return costs;
}

} // namespace

void QuestView::clear() {
    _done = {};
    _relics.clear();
}

void QuestView::apply(const net::QuestState& state) {
    _done = quest::Milestones{state.done};
}

void QuestView::apply(const net::RelicState& relic) {
    if (relic.lying) {
        _relics[relic.mechanism] = relic.position;
    } else {
        _relics.erase(relic.mechanism);
    }
}

PackedStringArray QuestView::milestones() const {
    return keysOf(_done);
}

Array QuestView::mechanisms() const {
    Array all;
    for (std::size_t rank = 0; rank < quest::mechanisms().size(); ++rank) {
        const quest::Mechanism& mechanism = quest::mechanisms()[rank];
        const auto missing = static_cast<std::uint16_t>(mechanism.needs.bits() & ~_done.bits());
        Dictionary shown;
        shown["rank"] = static_cast<int>(rank);
        shown["id"] = toGodot(mechanism.id);
        shown["grants"] = toGodot(quest::keyOf(mechanism.grants));
        shown["done"] = _done.has(mechanism.grants);
        shown["missing"] = keysOf(quest::Milestones{missing});
        shown["switch"] = mechanism.kind == quest::MechanismKind::Switch;
        shown["ride"] = mechanism.kind == quest::MechanismKind::Ride;
        shown["keypad"] = mechanism.kind == quest::MechanismKind::Keypad;
        shown["costs"] = costsOf(mechanism);
        if (const auto lying = _relics.find(static_cast<std::uint8_t>(rank)); lying != _relics.end()) {
            shown["position"] = units::toGodot(lying->second);
        }
        all.push_back(shown);
    }
    return all;
}

} // namespace odyssee::godot
