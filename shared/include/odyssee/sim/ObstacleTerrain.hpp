#pragma once

#include "odyssee/sim/Barrier.hpp"
#include "odyssee/sim/Terrain.hpp"

#include <array>
#include <cstdint>
#include <utility>
#include <vector>

namespace odyssee::sim {

/// Obstacle mobile : cylindre vertical (un arbre ou un rocher récoltable, qui disparaît une fois
/// épuisé et revient en repoussant). Unités 1/256 m, z vers le haut.
struct Obstacle {
    std::int32_t x = 0;
    std::int32_t y = 0;
    std::int32_t radius = 0;
    std::int32_t bottom = 0;
    std::int32_t top = 0;

    friend bool operator==(const Obstacle&, const Obstacle&) = default;
};

/// Un terrain (la carte) plus des obstacles qui changent en cours de partie : on bute dessus et
/// on peut monter dessus, comme sur les volumes de la carte. Le serveur et la prédiction du
/// client y mettent les mêmes ressources, pour trancher pareil.
///
/// Recherche linéaire : quelques centaines d'obstacles au plus (ressources de la carte côté
/// serveur, celles de la zone d'intérêt côté client).
class ObstacleTerrain final : public Terrain {
  public:
    /// `clearance` : rayon du joueur, ajouté à celui des obstacles. `base` doit survivre.
    ObstacleTerrain(const Terrain& base, std::int32_t clearance)
        : _base(&base), _clearance(clearance) {}

    void setObstacles(std::vector<Obstacle> obstacles) { _obstacles = std::move(obstacles); }
    [[nodiscard]] const std::vector<Obstacle>& obstacles() const { return _obstacles; }

    /// Les arènes fermées en ce moment (docs/BOSS.md).
    void setEnclosures(std::vector<Enclosure> enclosures) { _enclosures = std::move(enclosures); }

    /// Portes et murailles encore fermées (quest::closedBarriers).
    void setBarriers(std::vector<Barrier> barriers) { _barriers = std::move(barriers); }
    [[nodiscard]] const std::vector<Barrier>& barriers() const { return _barriers; }

    [[nodiscard]] std::int32_t groundHeight(std::int32_t x, std::int32_t y) const override;
    [[nodiscard]] std::int32_t groundBelow(std::int32_t x, std::int32_t y,
                                           std::int32_t z) const override;
    [[nodiscard]] bool isSolid(std::int32_t x, std::int32_t y, std::int32_t bottom,
                               std::int32_t top) const override;
    [[nodiscard]] const Enclosure*
    enclosureAround(const std::array<std::int32_t, 3>& feet) const override;

  private:
    [[nodiscard]] bool touches(const Obstacle& obstacle, std::int32_t x, std::int32_t y) const;

    const Terrain* _base;
    std::int32_t _clearance;
    std::vector<Obstacle> _obstacles;
    std::vector<Enclosure> _enclosures;
    std::vector<Barrier> _barriers;
};

} // namespace odyssee::sim
