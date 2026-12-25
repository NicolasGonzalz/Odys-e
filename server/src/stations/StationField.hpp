#pragma once

#include "ecs/Registry.hpp"

#include "odyssee/data/StationPlacement.hpp"
#include "odyssee/net/GameEvents.hpp"
#include "odyssee/net/GameMessages.hpp"
#include "odyssee/sim/ObstacleTerrain.hpp"
#include "odyssee/sim/Terrain.hpp"

#include <array>
#include <cstddef>
#include <cstdint>
#include <optional>
#include <span>
#include <vector>

namespace odyssee::server {

/// Composant : un poste posé (avec Placement et NetworkEntity).
struct Station {
    data::StationKind kind = data::StationKind::Workbench;
    bool fixed = false; ///< fait partie du monde : ni repris, ni sauvegardé
};

/// Composant : ce que contient un coffre (autant de cases que data::chestSlotsOf).
struct ChestSlots {
    std::vector<net::InventorySlot> slots;

    [[nodiscard]] bool empty() const;
};

/// Les postes du monde, entités de l'ECS : la table de cartographie de l'abri, et tout ce que les
/// joueurs posent (établi, forge, feu de camp, coffres…). Ils servent à tout le monde.
class StationField {
  public:
    static constexpr std::size_t kMaxStations = 256;
    /// Distance horizontale à laquelle on se sert d'un poste (3 m), écart de hauteur toléré.
    static constexpr std::int32_t kReach = 768;
    static constexpr std::int32_t kReachHeight = 512;
    /// Rayon autour du joueur dans lequel ses snapshots contiennent les postes (100 m).
    static constexpr std::int32_t kSnapshotRadius = 100 * 256;
    /// Place de la table de l'abri depuis le point d'apparition, en mètres (est, sud).
    static constexpr std::array<std::int32_t, 2> kShelterTableOffset{3, -2};

    /// Pose la table de l'abri, au sol (sous le plafond de l'abri s'il y en a un).
    void placeShelterTable(ecs::Registry& registry, const sim::Terrain& terrain,
                           const std::array<std::int32_t, 3>& spawn);

    /// Pose un poste ; un coffre est vide. std::nullopt si le plafond est atteint.
    std::optional<ecs::Entity> place(ecs::Registry& registry, const data::PlacedStation& where,
                                     bool fixed = false);
    void remove(ecs::Registry& registry, ecs::Entity station);

    /// Vrai si des pieds en `feet` sont à portée d'un poste de cette sorte.
    [[nodiscard]] bool isNear(const ecs::Registry& registry,
                              const std::array<std::int32_t, 3>& feet,
                              data::StationKind kind) const;
    /// Le poste de numéro réseau `id`, s'il est à portée de `feet`.
    [[nodiscard]] std::optional<ecs::Entity> within(const ecs::Registry& registry, net::EntityId id,
                                                    const std::array<std::int32_t, 3>& feet) const;
    /// Le poste le plus proche que le joueur regarde et peut reprendre.
    [[nodiscard]] std::optional<ecs::Entity> aimedAt(const ecs::Registry& registry,
                                                     const std::array<std::int32_t, 3>& feet,
                                                     std::uint16_t yaw) const;

    [[nodiscard]] std::vector<data::PlacedStation> placed(const ecs::Registry& registry) const;
    /// Ajoute les volumes des postes à `obstacles`.
    void appendObstacles(const ecs::Registry& registry, std::vector<sim::Obstacle>& obstacles) const;
    /// Ajoute à `entities` les postes à moins de kSnapshotRadius, sans dépasser `limit`.
    void appendNearby(const ecs::Registry& registry, const std::array<std::int32_t, 3>& around,
                      std::vector<net::EntityState>& entities, std::size_t limit) const;

    [[nodiscard]] std::span<const ecs::Entity> stations() const { return _stations; }

  private:
    [[nodiscard]] std::optional<net::EntityId> freeId(const ecs::Registry& registry) const;

    std::vector<ecs::Entity> _stations;
};

} // namespace odyssee::server
