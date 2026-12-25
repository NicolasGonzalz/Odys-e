#pragma once

#include "odyssee/core/Config.hpp"

#include <array>
#include <cstddef>
#include <cstdint>
#include <string_view>

namespace odyssee::server {

/// Les mouvements de la Sentinelle, dans l'ordre de art/exports/boss/sentinelle.json : leur rang
/// circule sur le réseau (net::kBossMoveMask). Un test vérifie que les deux restent d'accord.
enum class SentinelMove : std::uint8_t {
    Asleep,
    Wake,
    Idle,
    Walk,
    Burst,
    ChargeWindup,
    Charge,
    ChargeCrash,
    Slam,
    Search,
    VentOpen,
    Vent,
    VentClose,
    Flinch,
    Death,
};

struct SentinelMoveDef {
    std::string_view name; ///< dans le .json
    double seconds = 0.0;
};

inline constexpr std::array<SentinelMoveDef, 15> kSentinelMoves{{{"eteinte", 4.0},
                                                                 {"reveil", 6.0},
                                                                 {"repos", 4.0},
                                                                 {"marche", 2.0},
                                                                 {"rafale", 5.8},
                                                                 {"charge_elan", 1.5},
                                                                 {"charge", 1.0},
                                                                 {"charge_choc", 1.9},
                                                                 {"coup_bouclier", 3.6},
                                                                 {"balayage", 6.0},
                                                                 {"surchauffe_debut", 1.6},
                                                                 {"surchauffe", 2.0},
                                                                 {"surchauffe_fin", 1.5},
                                                                 {"touchee", 0.9},
                                                                 {"mort", 7.0}}};

/// Instants des coups, en secondes depuis le début du mouvement (événements du .json).
inline constexpr double kBurstStart = 1.3;
inline constexpr double kBurstEnd = 4.3;
inline constexpr double kSlamImpact = 1.52;
inline constexpr double kSearchStart = 1.4; ///< le faisceau, à droite, commence à balayer
inline constexpr double kSearchEnd = 4.0;   ///< il est arrivé à gauche
inline constexpr double kVentOpens = 1.0;

/// Vitesses auxquelles ses pieds ne glissent pas (m/s, .json).
inline constexpr double kWalkSpeed = 2.167;
inline constexpr double kChargeSpeed = 7.5;

[[nodiscard]] constexpr std::uint32_t toTicks(double seconds) {
    return static_cast<std::uint32_t>(seconds * kTickRate + 0.5);
}

[[nodiscard]] constexpr std::uint32_t lengthOf(SentinelMove move) {
    return toTicks(kSentinelMoves[static_cast<std::size_t>(move)].seconds);
}

} // namespace odyssee::server
