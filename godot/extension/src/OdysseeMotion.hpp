// Le déplacement du joueur local : la simulation de shared/ à pas fixe, prédite et réconciliée
// en ligne (client::Prediction), seule hors ligne. Godot ne fait que l'afficher.
#pragma once

#include "OdysseeCatalog.hpp"
#include "OdysseeConnection.hpp"
#include "OdysseeWorld.hpp"

#include "odyssee/client/Prediction.hpp"
#include "odyssee/net/GameMessages.hpp"
#include "odyssee/quest/Milestone.hpp"
#include "odyssee/sim/Movement.hpp"
#include "odyssee/sim/ObstacleTerrain.hpp"

#include <godot_cpp/classes/ref.hpp>
#include <godot_cpp/classes/ref_counted.hpp>
#include <godot_cpp/variant/dictionary.hpp>
#include <godot_cpp/variant/string.hpp>
#include <godot_cpp/variant/vector2.hpp>
#include <godot_cpp/variant/vector3.hpp>

#include <array>
#include <cstdint>
#include <memory>
#include <optional>

namespace odyssee::godot {

class OdysseeMotion : public ::godot::RefCounted {
    GDCLASS(OdysseeMotion, ::godot::RefCounted)

  public:
    // Mêmes valeurs que net::InputButton.
    enum Button {
        BUTTON_JUMP = 1 << 0,
        BUTTON_SPRINT = 1 << 1,
        BUTTON_CROUCH = 1 << 2,
        BUTTON_USE = 1 << 3,
        BUTTON_PRIMARY = 1 << 4,
        BUTTON_SECONDARY = 1 << 5,
        BUTTON_RELOAD = 1 << 6,
        BUTTON_MASK = 1 << 7,
    };

    /// `catalog` donne la forme des ressources : la prédiction bute sur les mêmes troncs et
    /// rochers que le serveur.
    void setup(const ::godot::Ref<OdysseeWorld>& world,
               const ::godot::Ref<OdysseeConnection>& connection,
               const ::godot::Ref<OdysseeCatalog>& catalog);

    /// Ce que le joueur demande en ce moment. `move` : x vers la droite, y vers l'avant (-1 à 1).
    /// `heading` et `pitch` : rotation.y et rotation.x de la caméra.
    void set_input(const ::godot::Vector2& move, double heading, double pitch, int buttons,
                   int heldSlot);

    /// Joue les pas de simulation dus depuis la dernière image.
    void update(double delta);

    /// Où se poserait ce poste (clé d'objet) devant le joueur : {position, heading, fits}. Vide si
    /// ce n'est pas un poste.
    [[nodiscard]] ::godot::Dictionary preview_station(const ::godot::String& itemKey);

    /// Vrai si le joueur peut puiser de l'eau devant lui (sim::isWaterAhead, comme le serveur).
    [[nodiscard]] bool is_water_ahead();

    /// Place les pieds ici (hors ligne : point de départ).
    void teleport(const ::godot::Vector3& feet);

    /// Pieds à afficher, entre les deux derniers pas.
    [[nodiscard]] ::godot::Vector3 get_feet_position() const;
    /// Vitesse en m/s.
    [[nodiscard]] ::godot::Vector3 get_velocity() const;
    [[nodiscard]] bool is_grounded() const { return _state.has(sim::kGrounded); }
    [[nodiscard]] bool is_crouched() const { return _state.has(sim::kCrouched); }
    [[nodiscard]] bool is_sprinting() const { return _state.has(sim::kSprinting); }
    [[nodiscard]] bool is_exhausted() const { return _state.has(sim::kExhausted); }
    /// Endurance de 0 à 1.
    [[nodiscard]] float get_stamina() const;
    /// Recalages réels sur le serveur depuis la connexion (HUD réseau).
    [[nodiscard]] int get_corrections() const;

  protected:
    static void _bind_methods();

  private:
    void step();
    void stepOffline();
    void stepOnline();
    void followServer();
    void startPrediction(const net::Snapshot& snapshot, net::PlayerId self);
    const sim::Terrain& movementTerrain();
    void updateObstacles(const net::Snapshot& snapshot);
    void updateBarriers();

    ::godot::Ref<OdysseeWorld> _world;
    ::godot::Ref<OdysseeConnection> _connection;
    ::godot::Ref<OdysseeCatalog> _catalog;
    /// Le terrain de la carte plus les ressources vues dans le dernier snapshot.
    std::unique_ptr<sim::ObstacleTerrain> _movement;
    const sim::Terrain* _movementBase = nullptr;
    std::optional<quest::Milestones> _barriersFor; ///< étapes pour lesquelles les murs de _movement sont calculés
    std::unique_ptr<client::Prediction> _prediction;
    std::uint32_t _predictionSession = 0;
    std::uint64_t _seenSnapshot = 0;

    net::InputCommand _input;
    sim::PlayerState _state;
    std::array<std::int32_t, 3> _previousShown{};
    std::array<std::int32_t, 3> _currentShown{};
    double _accumulated = 0.0;
};

} // namespace odyssee::godot

VARIANT_ENUM_CAST(odyssee::godot::OdysseeMotion::Button);
