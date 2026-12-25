#pragma once

#include "odyssee/net/GameEvents.hpp"

#include <cstdint>
#include <set>
#include <utility>

namespace odyssee::server {

/// Composant : le carnet de survie d'un joueur (docs/BRACELET.md § 5), ses premières fois.
struct Notebook {
    std::set<std::pair<net::NoteKind, std::uint16_t>> notes;

    /// Vrai si c'est la première fois.
    bool learn(net::NoteKind kind, std::uint16_t subject) {
        return notes.emplace(kind, subject).second;
    }
};

} // namespace odyssee::server
