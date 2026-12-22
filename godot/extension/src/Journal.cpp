#include "Journal.hpp"

#include <algorithm>
#include <set>

namespace odyssee::godot {

bool Journal::add(const net::JournalEntry& entry) {
    const bool known = std::any_of(_entries.begin(), _entries.end(), [&](const auto& kept) {
        return kept.clue == entry.clue && kept.version == entry.version;
    });
    if (!known) {
        _entries.push_back(entry);
    }
    return !known;
}

std::vector<std::uint8_t> Journal::understoodSteps(const data::StoryCatalog& story) const {
    std::set<std::uint8_t> steps;
    for (const net::JournalEntry& entry : _entries) {
        const data::ClueDef* clue = story.clue({entry.clue});
        if (clue && clue->reveals) {
            steps.insert(clue->step);
        }
    }
    return {steps.begin(), steps.end()};
}

std::vector<std::string> Journal::memories(const data::StoryCatalog& story,
                                           std::optional<data::SurvivorId> self) const {
    std::vector<std::string> found;
    for (const net::JournalEntry& entry : _entries) {
        const data::ClueDef* clue = story.clue({entry.clue});
        const bool mine = clue && clue->personal() && self && clue->owner->value == self->value;
        if (mine && entry.version == net::ClueVersion::Full) {
            found.push_back(clue->memory);
        }
    }
    return found;
}

} // namespace odyssee::godot
