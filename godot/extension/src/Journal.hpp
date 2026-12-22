// Le journal du joueur (T049) d'après les événements du serveur : indices lus, étapes du fil
// comprises, souvenirs retrouvés. Sans Godot : OdysseeSession l'expose.
#pragma once

#include "odyssee/data/StoryCatalog.hpp"
#include "odyssee/net/GameEvents.hpp"

#include <cstdint>
#include <optional>
#include <span>
#include <string>
#include <vector>

namespace odyssee::godot {

class Journal {
  public:
    /// Ajoute l'entrée si elle est nouvelle (même indice, même version) ; vrai si ajoutée.
    bool add(const net::JournalEntry& entry);
    void clear() { _entries.clear(); }

    [[nodiscard]] std::span<const net::JournalEntry> entries() const { return _entries; }

    /// Étapes du fil comprises (un indice lu qui la révèle), dans l'ordre.
    [[nodiscard]] std::vector<std::uint8_t> understoodSteps(const data::StoryCatalog& story) const;

    /// Souvenirs des indices personnels de `self` lus en version complète.
    [[nodiscard]] std::vector<std::string> memories(const data::StoryCatalog& story,
                                                    std::optional<data::SurvivorId> self) const;

  private:
    std::vector<net::JournalEntry> _entries;
};

} // namespace odyssee::godot
