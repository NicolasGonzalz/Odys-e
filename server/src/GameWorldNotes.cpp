// Le carnet de survie (T078, docs/BRACELET.md § 5) : les premières fois de chaque joueur.
#include "GameWorld.hpp"

#include <algorithm>

namespace odyssee::server {

namespace {

/// La clé stable d'une définition, et le chemin inverse : une sauvegarde survit à l'ordre des fichiers.
template <typename Definitions>
std::string keyAt(const Definitions& definitions, std::uint16_t rank) {
    return rank < definitions.size() ? definitions[rank].key : std::string{};
}

template <typename Definitions>
std::optional<std::uint16_t> rankOf(const Definitions& definitions, const std::string& key) {
    const auto found = std::ranges::find_if(definitions, [&](const auto& def) { return def.key == key; });
    if (found == definitions.end()) {
        return std::nullopt;
    }
    return static_cast<std::uint16_t>(found - definitions.begin());
}

} // namespace

/// Appelle `use` avec les définitions dont parle cette sorte de page.
template <typename Use> auto GameWorld::withSubjects(net::NoteKind kind, Use use) const {
    switch (kind) {
    case net::NoteKind::Crafted:
        return use(_catalog.recipes());
    case net::NoteKind::Consumed:
        return use(_catalog.items());
    case net::NoteKind::Hunted:
        return use(_fauna.kinds());
    case net::NoteKind::Harvested:
        break;
    }
    return use(_resources.types() ? _resources.types()->types() : std::span<const data::ResourceDef>{});
}

void GameWorld::note(net::PlayerId player, net::NoteKind kind, std::uint16_t subject) {
    if (player >= kMaxPlayers || !_players[player]) {
        return;
    }
    if (_registry.get<Notebook>(*_players[player])->learn(kind, subject)) {
        _outbox[player].push_back(net::SurvivalNote{kind, subject, true});
    }
}

void GameWorld::greetNotes(net::PlayerId player) {
    for (const auto& [kind, subject] : _registry.get<Notebook>(*_players[player])->notes) {
        _outbox[player].push_back(net::SurvivalNote{kind, subject, false});
    }
}

std::vector<SavedNote> GameWorld::savedNotes(const Notebook& notebook) const {
    std::vector<SavedNote> saved;
    for (const auto& [kind, subject] : notebook.notes) {
        std::string key = withSubjects(kind, [&](auto defs) { return keyAt(defs, subject); });
        saved.push_back({static_cast<std::uint8_t>(kind), std::move(key)});
    }
    return saved;
}

Notebook GameWorld::notebookFrom(const std::vector<SavedNote>& saved) const {
    Notebook notebook;
    for (const SavedNote& page : saved) {
        const auto kind = static_cast<net::NoteKind>(page.kind);
        if (page.kind < 1 || page.kind > static_cast<std::uint8_t>(net::NoteKind::Hunted)) {
            continue; // base abîmée
        }
        if (const auto rank = withSubjects(kind, [&](auto defs) { return rankOf(defs, page.key); })) {
            (void)notebook.learn(kind, *rank);
        }
    }
    return notebook;
}

} // namespace odyssee::server
