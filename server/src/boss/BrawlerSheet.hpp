#pragma once

#include "boss/Boss.hpp"

#include "odyssee/data/AttackDef.hpp"

#include <array>
#include <cstdint>
#include <span>
#include <string_view>

namespace odyssee::server {

/// Les mouvements que tous ces boss ont, dans cet ordre au début de art/exports/boss/<boss>.json ; leurs
/// attaques suivent. Leur rang circule sur le réseau (net::kBossMoveMask).
namespace common_move {
enum : std::uint8_t { Asleep, Wake, Idle, Walk, OpenStart, Open, OpenEnd, Flinch, Death, FirstAttack };
}

struct MoveDef {
    std::string_view name; ///< dans le .json
    double seconds = 0.0;
};

/// Où porte un coup, vu de dessus. Les caps sont en degrés par rapport au boss, positifs vers sa droite.
enum class HitShape : std::uint8_t {
    Disk,   ///< un cercle de rayon `reach`, centré à (`ahead`, `aside`)
    Ring,   ///< une onde partie de (`ahead`, `aside`) qui s'élargit jusqu'à `reach`
    Cone,   ///< un jet de longueur `reach` et de demi-angle `half`, qui balaie de `yawFrom` à `yawTo`
    Runner, ///< un disque de rayon `half` qui file de `ahead` à `reach` au cap `yawFrom`
};

/// Un coup : pendant le mouvement `move`, de `from` à `until` (secondes, événements du .json).
struct BossBlowDef {
    std::uint8_t move = 0;
    HitShape shape = HitShape::Disk;
    double from = 0.0;
    double until = 0.0;
    double ahead = 0.0;
    double aside = 0.0;
    double reach = 0.0;
    double half = 0.0;
    double yawFrom = 0.0;
    double yawTo = 0.0;
    std::uint32_t damage = 0;
    double push = 0.0; ///< m/s, vers l'extérieur
    double lift = 0.0;
    std::uint32_t toxin = 0;       ///< points de poison
    std::uint32_t everyTicks = 0;  ///< 0 : une seule fois ; sinon, tant qu'on y reste
    bool jumpable = false;         ///< on l'évite en sautant
    bool stopped = false;          ///< un mur ou un pilier protège
    bool gas = false;              ///< le masque à gaz protège
};

/// Quand choisir une attaque.
struct BossAttackDef {
    std::uint8_t move = 0; ///< son premier mouvement ; une charge enchaîne élan, course, choc (rangs qui se suivent)
    double near = 0.0;     ///< distance de la cible (m)
    double far = 0.0;
    double weight = 1.0;
    double aimUntil = 0.0; ///< il suit sa cible jusque-là (s), puis le cap est pris
    bool charge = false;
    bool anywhere = false;    ///< porte tout autour de lui : pas besoin de faire face
    bool furiousOnly = false; ///< gardée pour la fin du combat
    /// Assez de dégâts avant `breakUntil` : l'attaque avorte et il s'ouvre (0 : rien ne l'arrête).
    std::int32_t breakDamage = 0;
    double breakUntil = 0.0;
};

/// Ce qui est percuté pendant une charge.
struct RamDef {
    double speed = 8.0;  ///< m/s
    double ahead = 3.0;  ///< portée devant son centre
    double half = 1.8;   ///< demi-largeur
    std::uint32_t damage = 40;
};

/// Où il est fragile.
struct WeakSpotDef {
    double yaw = 0.0;     ///< degrés : 0 devant, 180 derrière
    double cone = 75.0;   ///< demi-angle d'où on l'atteint
    bool always = false;  ///< même sans être ouvert (la cuve dans le dos du Décontamineur)
};

/// L'arène qui se ferme : un disque, ou une boîte dans l'axe du boss endormi si `halfWidth` n'est pas nul.
struct ArenaDef {
    double ahead = 0.0; ///< son centre, devant le boss endormi
    double halfLength = 40.0;
    double halfWidth = 0.0;
    double below = 12.0;
    double above = 40.0;
};

struct SpoilDef {
    std::string_view item;
    std::uint16_t count = 0;
};

/// Tout ce qui distingue un boss d'un autre (docs/BOSS.md).
struct BrawlerSheet {
    std::string_view marker; ///< son marqueur de carte, et son nom dans le journal du serveur
    std::string_view model;  ///< art/exports/boss/<model>.json
    std::uint8_t species = 0;
    BossShape shape;
    ArenaDef arena;
    std::int32_t health = 0;
    std::int32_t healthPerExtraPlayer = 0;
    double wakeDistance = 20.0;
    double giveUpRadius = 75.0;
    double walkSpeed = 0.0; ///< 0 : enraciné, il se tourne sans bouger
    double turnSpeed = 60.0;
    double keepAway = 5.0;  ///< il s'arrête à cette distance de sa cible
    std::uint32_t attacksBeforeOpen = 3;
    std::uint32_t openLoops = 3;
    double pauseSeconds = 0.8;
    WeakSpotDef weak;
    double armor = 0.3;                  ///< part des dégâts qui passe, hors point faible
    std::array<double, 4> resistances{}; ///< contondant, tranchant, perçant, balle : par data::DamageType ; négatif : faiblesse
    RamDef ram;
    std::span<const MoveDef> moves;
    std::span<const BossAttackDef> attacks;
    std::span<const BossBlowDef> blows;
    std::span<const SpoilDef> spoils;

    [[nodiscard]] std::uint32_t ticksOf(std::uint8_t move) const {
        return toTicks(moves[move].seconds);
    }
};

/// Au plus autant de coups par boss (Brawler::alreadyHit).
inline constexpr std::size_t kMaxBossBlows = 24;

/// La fiche du boss de ce marqueur de carte ; nullptr s'il n'en a pas (la Sentinelle a son propre code, le
/// Cœur originel n'existe pas encore).
[[nodiscard]] const BrawlerSheet* brawlerSheetOf(std::string_view marker);
[[nodiscard]] std::span<const BrawlerSheet* const> brawlerSheets();

} // namespace odyssee::server
