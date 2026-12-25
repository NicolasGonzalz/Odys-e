#pragma once

#include <cstddef>
#include <cstdint>
#include <initializer_list>
#include <optional>
#include <string_view>

namespace odyssee::quest {

/// Les étapes de la trame principale (docs/ZONES.md), communes à tout le groupe. Valeurs figées : le
/// numéro voyage sur le réseau, la clé (keyOf) est dans la sauvegarde.
enum class Milestone : std::uint8_t {
    ShelterPower = 0,    ///< le courant de l'Abri est revenu
    CityShard = 1,       ///< les trois morceaux de la Grande Clé : celui du fourgon de la ville,
    MarshShard = 2,      ///< celui de la Mère des marais,
    SnowShard = 3,       ///< celui de la Sentinelle
    GateKey = 4,         ///< la Grande Clé, refondue à la forge
    GateOpen = 5,        ///< la Grande Porte est ouverte
    BarracksPower = 6,   ///< le courant du grand bunker, aile par aile
    GeneratorsPower = 7,
    StasisPower = 8,
    WallDown = 9,        ///< la muraille de la zone 5 est tombée
    VaultPlain = 10,     ///< hors de la trame : les bunkers à code (grottes de récompense) ouverts, plaine,
    VaultHeart = 11,     ///< derrière la muraille,
    VaultSlope = 12,     ///< sous le plateau,
    VaultSnow = 13,      ///< dans la neige,
    VaultCity = 14,      ///< au bord de la ville
};
inline constexpr std::size_t kMilestoneCount = 15;

/// Un ensemble d'étapes.
class Milestones {
  public:
    constexpr Milestones() = default;
    constexpr explicit Milestones(std::uint16_t bits) : _bits(bits & kKnown) {}
    constexpr Milestones(std::initializer_list<Milestone> steps) {
        for (const Milestone step : steps) {
            add(step);
        }
    }

    constexpr void add(Milestone step) { _bits = static_cast<std::uint16_t>(_bits | bitOf(step)); }
    [[nodiscard]] constexpr bool has(Milestone step) const { return (_bits & bitOf(step)) != 0; }
    [[nodiscard]] constexpr bool hasAll(Milestones wanted) const { return (_bits & wanted._bits) == wanted._bits; }
    [[nodiscard]] constexpr std::uint16_t bits() const { return _bits; }

    friend constexpr bool operator==(const Milestones&, const Milestones&) = default;

  private:
    static constexpr std::uint16_t kKnown = (1U << kMilestoneCount) - 1U;
    static constexpr std::uint16_t bitOf(Milestone step) {
        return static_cast<std::uint16_t>(1U << static_cast<unsigned>(step));
    }

    std::uint16_t _bits = 0;
};

[[nodiscard]] std::string_view keyOf(Milestone step);
[[nodiscard]] std::optional<Milestone> milestoneFrom(std::string_view key);

} // namespace odyssee::quest
