#pragma once

#include "odyssee/data/AttackDef.hpp"
#include "odyssee/data/RecipeDef.hpp"

#include <array>
#include <cstddef>
#include <cstdint>
#include <optional>
#include <string>
#include <string_view>
#include <vector>

namespace odyssee::data {

/// Animaux au plus : leur rang tient sur 4 bits dans les drapeaux d'entité (net::kAnimalSpeciesShift).
inline constexpr std::size_t kMaxCreatures = 16;

/// Le caractère d'un animal : ce qu'il fait quand il remarque quelqu'un.
enum class Temper : std::uint8_t {
    Timid,  ///< s'immobilise, puis fuit
    Fierce, ///< menace, puis charge si on insiste
    Hunter, ///< chasse en meute
    Bird,   ///< s'envole
};

/// « timid », « fierce », « hunter », « bird » → caractère (nullopt si inconnu).
[[nodiscard]] std::optional<Temper> parseTemper(std::string_view text);

/// Le coup d'un animal. Longueurs en centimètres, durées en millisecondes.
struct CreatureAttack {
    std::uint16_t damage = 0;
    std::uint16_t reachCm = 0;
    std::uint16_t lengthMs = 0;  ///< durée du mouvement « attaque »
    std::uint16_t momentMs = 0;  ///< instant où il porte

    friend bool operator==(const CreatureAttack&, const CreatureAttack&) = default;
};

/// Le vol d'un oiseau.
struct CreatureFlight {
    std::uint16_t heightCm = 0;
    std::uint16_t takeOffMs = 0; ///< durée du mouvement « envol »
    std::uint16_t landingMs = 0; ///< durée du mouvement « atterrit »

    friend bool operator==(const CreatureFlight&, const CreatureFlight&) = default;
};

/// Un animal, tel que lu dans data/creatures.txt. Le serveur seul le fait vivre (server/src/fauna/) ;
/// le client n'en lit que le nom et le modèle.
struct CreatureDef {
    std::uint8_t rank = 0;
    std::string key;   ///< identifiant texte stable : `wolf`
    std::string name;  ///< nom affiché (français, UTF-8)
    std::string model; ///< art/exports/faune/<model>.glb
    Temper temper = Temper::Timid;
    std::uint16_t health = 1;
    std::array<std::int16_t, 4> resistPercent{}; ///< par DamageType ; négatif : faiblesse
    std::uint8_t groupLeast = 1;
    std::uint8_t groupMost = 1;
    std::uint16_t roamCm = 0;
    std::uint16_t sightCm = 0;
    std::array<std::uint16_t, 3> paceCm{}; ///< marche, trot, course (cm/s) ; oiseau : sol, plané, vol
    std::uint16_t bodyRadiusCm = 0;
    std::uint16_t bodyHeightCm = 0;
    std::optional<CreatureAttack> attack;
    std::optional<CreatureFlight> flight;
    std::uint8_t carves = 1;      ///< coups pour le dépecer
    std::vector<ItemStack> loot;  ///< entier avec une lame, à moitié sans
    std::vector<ItemStack> skins; ///< seulement avec une lame

    friend bool operator==(const CreatureDef&, const CreatureDef&) = default;
};

} // namespace odyssee::data
