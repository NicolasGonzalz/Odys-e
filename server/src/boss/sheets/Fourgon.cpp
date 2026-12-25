// Le Gardien du recrutement (zone 2) : un fourgon anti-émeute que les racines conduisent. Il fonce, dérape, arrose. Lancé
// dans un mur, son capot s'ouvre : les racines du moteur sont à nu (docs/BOSS.md).
#include "boss/sheets/Sheets.hpp"

namespace odyssee::server::sheets {

namespace {

enum : std::uint8_t { Cannon = common_move::FirstAttack, Drift, Whip, ChargeWindup, Charge, ChargeCrash, Siren };

constexpr std::array<MoveDef, 16> kMoves{{{"eteint", 4.0}, {"reveil", 4.0}, {"repos", 4.0},
    {"roule", 2.0}, {"ouvre_debut", 1.4}, {"ouvert", 2.0}, {"ouvre_fin", 1.2}, {"touche", 0.9},
    {"mort", 6.0}, {"canon", 5.0}, {"derapage", 2.6}, {"racines", 3.4}, {"charge_elan", 1.7},
    {"charge", 1.0}, {"charge_choc", 1.9}, {"sirene", 4.0}}};

constexpr std::array<BossAttackDef, 5> kAttacks{{
    {.move = Cannon, .near = 6.0, .far = 24.0, .weight = 3.0, .aimUntil = 1.0},
    {.move = Drift, .near = 0.0, .far = 8.5, .weight = 4.0, .anywhere = true},
    {.move = Whip, .near = 3.0, .far = 13.0, .weight = 3.0, .aimUntil = 1.0},
    {.move = ChargeWindup, .near = 9.0, .far = 40.0, .weight = 4.0, .aimUntil = 1.2, .charge = true},
    {.move = Siren, .near = 0.0, .far = 26.0, .weight = 3.0, .anywhere = true, .furiousOnly = true},
}};

constexpr std::array<BossBlowDef, 6> kBlows{{
    {.move = Cannon, .shape = HitShape::Cone, .from = 1.3, .until = 4.2, .reach = 23.0, .half = 8.0,
     .yawFrom = 50.0, .yawTo = -50.0, .damage = 3, .push = 5.0, .everyTicks = 3, .stopped = true},
    {.move = Drift, .shape = HitShape::Disk, .from = 0.8, .until = 1.6, .reach = 6.0, .damage = 30,
     .push = 10.0, .lift = 4.0},
    {.move = Whip, .shape = HitShape::Disk, .from = 1.4, .ahead = 6.0, .reach = 2.8, .damage = 35,
     .push = 6.0, .lift = 4.0},
    {.move = Whip, .shape = HitShape::Ring, .from = 1.45, .until = 2.35, .ahead = 6.0, .reach = 13.0,
     .damage = 18, .push = 4.0, .lift = 3.5, .jumpable = true},
    {.move = Siren, .shape = HitShape::Ring, .from = 1.3, .until = 2.0, .reach = 26.0, .damage = 12,
     .push = 5.0, .stopped = true},
    {.move = Siren, .shape = HitShape::Ring, .from = 2.3, .until = 3.0, .reach = 26.0, .damage = 12,
     .push = 5.0, .stopped = true},
}};

constexpr std::array<SpoilDef, 4> kSpoils{{{"gun_part", 4}, {"battery", 3}, {"ingot", 8}, {"pistol_ammo", 30}}};

} // namespace

constexpr BrawlerSheet kFourgon{
    .marker = "gardien_recrutement",
    .model = "fourgon",
    .species = 3,
    .shape = {.nose = 2.2, .tail = -2.2, .radius = 1.6, .height = 3.2, .stride = 0.7, .eye = 2.6, .elbowRoom = 2.0,
              .strikeRadius = 1.8, .strikeHeight = 3.6},
    .arena = {.ahead = 0.0, .halfLength = 42.8},
    .health = 850,
    .healthPerExtraPlayer = 520,
    .wakeDistance = 26.0,
    .walkSpeed = 4.0,
    .turnSpeed = 75.0,
    .keepAway = 6.0,
    .openLoops = 3,
    .pauseSeconds = 0.8,
    .weak = {.yaw = 0.0, .cone = 70.0},
    .armor = 0.25,
    .resistances = {-0.2, 0.4, 0.2, 0.0},
    .ram = {.speed = 12.0, .ahead = 4.3, .half = 1.7, .damage = 45},
    .moves = kMoves,
    .attacks = kAttacks,
    .blows = kBlows,
    .spoils = kSpoils,
};

} // namespace odyssee::server::sheets
