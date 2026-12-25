#pragma once

#include "ConnectedPlayer.hpp"
#include "InputQueue.hpp"
#include "Magazines.hpp"

#include "odyssee/data/StoryDef.hpp"
#include "odyssee/net/ControlMessages.hpp"
#include "odyssee/net/GameMessages.hpp"
#include "odyssee/sim/Movement.hpp"

#include <array>
#include <optional>
#include <cstdint>
#include <string>

namespace odyssee::server {

/// Composants des entités du monde (ecs::Registry) : des données, sans logique.

/// Tout ce qui se déplace par la simulation partagée (joueurs ; créatures plus tard).
struct Motion {
    sim::PlayerState state;
};

/// Une entité pilotée par un joueur connecté : ses inputs reçus et où il en est.
struct PlayerControl {
    net::PlayerId id = 0;
    ConnectionGeneration generation = 0; ///< connexion qui occupe la place (voir syncPlayers)
    std::string name;                    ///< retrouve sa sauvegarde (T053)
    /// Faux si un autre joueur du même nom était déjà là à la connexion : celui-ci repart de zéro
    /// et n'est pas sauvegardé (sinon les deux écraseraient la même sauvegarde).
    bool saved = true;
    /// Le survivant qu'il incarne (T049) ; vide tant qu'il n'en a pas choisi.
    std::optional<data::SurvivorId> survivor;
    net::Tick lastProcessedInput = 0;
    InputQueue inputs;
    net::InputCommand lastCommand;   ///< dernier input appliqué (reçu ou deviné)
    std::uint32_t guessedInARow = 0; ///< inputs devinés depuis le dernier input reçu
    /// Boutons enfoncés pendant ce tick (et pas au précédent) : un appui sur E mange une fois.
    std::uint16_t pressedThisTick = 0;
};

/// Le bras armé d'un joueur (docs/COMBAT.md) : ticks avant de pouvoir refrapper, et ses chargeurs.
struct WeaponArm {
    std::uint32_t cooldownTicks = 0;
    Magazines magazines;
};

/// Le geste en cours d'un joueur sur un poste (clic droit) : le reprendre demande de tenir le bouton.
struct Builder {
    std::uint32_t heldTicks = 0;
    bool spent = false; ///< ce clic a déjà servi : attendre qu'il soit relâché
};

/// Où le joueur réapparaît après sa mort (T052) : son point d'apparition, ou le
/// dernier sac de couchage où il a dormi. En 1/256 m, cap quantifié.
struct RestPoint {
    std::array<std::int32_t, 3> position{};
    std::uint16_t yaw = 0;

    friend bool operator==(const RestPoint&, const RestPoint&) = default;
};

} // namespace odyssee::server
