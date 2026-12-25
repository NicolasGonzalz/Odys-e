// Où en est le groupe dans la trame principale, d'après le serveur : étapes franchies, morceaux de clé au sol.
#pragma once

#include "odyssee/net/GameEvents.hpp"
#include "odyssee/quest/Milestone.hpp"

#include <godot_cpp/variant/array.hpp>
#include <godot_cpp/variant/packed_string_array.hpp>

#include <map>

namespace odyssee::godot {

class QuestView {
  public:
    void clear();
    void apply(const net::QuestState& state);
    void apply(const net::RelicState& relic);

    /// Les clés des étapes franchies (quest::keyOf), dans l'ordre de la trame.
    [[nodiscard]] ::godot::PackedStringArray milestones() const;
    /// Tous les mécanismes : {rank, id, grants (clé), done, missing (clés), switch, ride, keypad,
    /// costs (clé d'objet -> nombre)}, et `position` pour un morceau au
    /// sol. La place d'un interrupteur est un marqueur de la carte.
    [[nodiscard]] ::godot::Array mechanisms() const;

  private:
    quest::Milestones _done;
    std::map<std::uint8_t, std::array<std::int32_t, 3>> _relics;
};

/// Les clés de ces étapes.
[[nodiscard]] ::godot::PackedStringArray keysOf(quest::Milestones steps);

} // namespace odyssee::godot
