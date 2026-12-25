#pragma once

#include "boss/Brawler.hpp"
#include "boss/WeaponStrike.hpp"

#include "odyssee/core/Config.hpp"
#include "odyssee/net/GameEvents.hpp"
#include "odyssee/sim/Enclosure.hpp"

#include <array>
#include <optional>
#include <span>
#include <string_view>
#include <variant>
#include <vector>

namespace odyssee::server {

/// Un boss, son arène, et ce que le monde a déjà dit d'eux à chaque joueur.
struct BossLair {
    std::variant<Sentinel, Brawler> boss;
    bool closed = false; ///< l'arène retient ceux qui y sont
    /// Dernière vie annoncée (maxHealth à 0 : aucun combat affiché), et l'arène telle qu'il la connaît.
    std::array<net::BossStatus, kMaxPlayers> told{};
    std::array<bool, kMaxPlayers> toldClosed{};
};

/// Sa carcasse reste là 2 minutes, puis il dort de nouveau dans sa tanière 30 minutes après sa mort.
inline constexpr std::uint32_t kCarcassTicks = 120 * kTickRate;
inline constexpr std::uint32_t kRespawnTicks = 1800 * kTickRate;

/// La tanière du boss de ce marqueur ; rien s'il n'est pas encore dans le jeu.
[[nodiscard]] std::optional<BossLair> lairOf(std::string_view marker, const Spot& home, double yaw,
                                             net::EntityId id);

// Ce que la Sentinelle et les boss à fiche font chacun à leur façon.
[[nodiscard]] Boss& bodyOf(BossLair& lair);
[[nodiscard]] const Boss& bodyOf(const BossLair& lair);
[[nodiscard]] std::uint8_t speciesOf(const BossLair& lair);
[[nodiscard]] std::uint8_t moveOf(const BossLair& lair);
[[nodiscard]] bool isAsleep(const BossLair& lair);
[[nodiscard]] bool isDead(const BossLair& lair);
[[nodiscard]] std::string_view markerOf(const BossLair& lair);
[[nodiscard]] std::span<const SpoilDef> spoilsOf(const BossLair& lair);
/// Vrai pendant le tick où son agonie se termine : il laisse son butin.
[[nodiscard]] bool isDropping(const BossLair& lair);
void think(BossLair& lair, std::span<const Fighter> fighters, const sim::Terrain& terrain);
[[nodiscard]] std::vector<Blow> blowsOf(BossLair& lair, std::span<const Fighter> fighters,
                                        const sim::Terrain& terrain);
[[nodiscard]] std::optional<BossStrike> strike(const BossLair& lair, const sim::PlayerState& player,
                                               const data::AttackDef& attack,
                                               const sim::Terrain& terrain);
void hurt(BossLair& lair, std::int32_t damage, net::PlayerId player);
void sleepAgain(BossLair& lair);

/// L'arène de ce boss, fermée ou non.
[[nodiscard]] sim::Enclosure enclosureOf(const BossLair& lair);
/// Ferme l'arène dès qu'il se bat et que quelqu'un y est ; la rouvre à sa mort, ou s'il n'y a plus personne.
void closeOrOpen(BossLair& lair, std::span<const Fighter> fighters);

/// Ajoute le boss à un snapshot s'il est assez près (kBossSightRadius) et s'il a encore un corps.
inline constexpr double kBossSightRadius = 260.0;
void appendBoss(const BossLair& lair, const std::array<std::int32_t, 3>& around,
                std::vector<net::EntityState>& entities);

} // namespace odyssee::server
