#pragma once

#include "odyssee/quest/Mechanism.hpp"
#include "odyssee/world/WorldFile.hpp"

#include <array>
#include <cstdint>
#include <map>
#include <optional>
#include <span>

namespace odyssee::server {

/// Où en est le groupe dans la trame principale : étapes franchies, artefacts au sol, mécanismes de la carte.
class QuestLog {
  public:
    using Position = std::array<std::int32_t, 3>;

    /// Les marqueurs MarkerKind::Mechanism de la carte ; ceux que le jeu ne connaît pas sont ignorés.
    void setPlaces(std::span<const world::Marker> markers);

    [[nodiscard]] quest::Milestones done() const { return _done; }
    /// Reprise d'une sauvegarde, tests.
    void restore(quest::Milestones done) { _done = done; }

    /// L'artefact de ce boss tombe ici. Son rang, ou rien si le groupe l'a déjà (ou s'il n'en laisse pas).
    std::optional<std::uint8_t> dropRelic(std::string_view boss, const Position& at);
    /// Les artefacts tombés et pas encore ramassés, par rang de mécanisme.
    [[nodiscard]] const std::map<std::uint8_t, Position>& lyingRelics() const { return _relics; }

    /// Quelqu'un, debout en `feet`, se sert de ce mécanisme : l'étape franchie, ou rien (trop loin, déjà fait,
    /// ou il manque quelque chose).
    std::optional<quest::Milestone> use(std::uint8_t rank, const Position& feet);

    /// Ce mécanisme est à portée et rien ne lui manque : il peut servir (`use` le fait, sauf pour un wagon).
    [[nodiscard]] bool isReady(std::uint8_t rank, const Position& feet) const;
    /// Sa place, et le cap de ce qui y est posé ; rien si la carte ne l'a pas.
    [[nodiscard]] const world::Marker* markerOf(std::string_view id) const;

    /// Cette étape peut-elle être fabriquée maintenant ? Puis : elle l'est.
    [[nodiscard]] bool canCraft(quest::Milestone step) const;
    /// Faux si elle l'était déjà (deux joueurs à la forge en même temps).
    bool craft(quest::Milestone step);

  private:
    [[nodiscard]] std::optional<Position> placeOf(std::uint8_t rank) const;

    quest::Milestones _done;
    std::map<std::uint8_t, Position> _relics;
    std::map<std::uint8_t, world::Marker> _switches;
};

} // namespace odyssee::server
