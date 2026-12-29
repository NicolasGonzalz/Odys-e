// Le Décontamineur (mini-boss, zone 3) : sa cave, sa lance, ses griffes. Le hublot de sa cuve, dans son dos, est
// toujours fragile ; s'il rate sa ruée contre un mur, il s'écroule un moment (docs/BOSS.md).
#include "boss/sheets/Sheets.hpp"

namespace odyssee::server::sheets {

namespace {

enum : std::uint8_t { Spray = common_move::FirstAttack, Claws, RushWindup, Rush, RushFall, Cloud };

constexpr std::array<MoveDef, 15> kMoves{{{"endormi", 6.0}, {"reveil", 3.4}, {"repos", 6.0},
    {"marche", 1.6}, {"ouvre_debut", 1.2}, {"ouvert", 2.0}, {"ouvre_fin", 1.2}, {"touche", 0.8},
    {"mort", 5.0}, {"jet", 4.6}, {"griffes", 2.4}, {"ruee_elan", 1.1}, {"ruee", 0.8}, {"ruee_chute", 1.5},
    {"nuage", 3.6}}};

constexpr std::array<BossAttackDef, 4> kAttacks{{
    {.move = Spray, .near = 2.0, .far = 10.0, .weight = 3.0, .aimUntil = 0.9},
    {.move = Claws, .near = 0.0, .far = 3.6, .weight = 5.0, .aimUntil = 1.1},
    {.move = RushWindup, .near = 5.0, .far = 20.0, .weight = 3.0, .aimUntil = 0.8, .charge = true},
    {.move = Cloud, .near = 0.0, .far = 5.5, .weight = 1.5, .anywhere = true},
}};

constexpr std::array<BossBlowDef, 4> kBlows{{
    {.move = Spray, .shape = HitShape::Cone, .from = 1.2, .until = 3.4, .reach = 9.5, .half = 10.0,
     .yawFrom = 42.0, .yawTo = -42.0, .damage = 5, .toxin = 3, .everyTicks = 4, .stopped = true},
    {.move = Claws, .shape = HitShape::Disk, .from = 0.8, .ahead = 2.2, .aside = -0.4, .reach = 1.7,
     .damage = 16, .push = 3.0},
    {.move = Claws, .shape = HitShape::Disk, .from = 1.35, .ahead = 2.6, .reach = 1.9, .damage = 18,
     .push = 5.0, .lift = 2.0},
    {.move = Cloud, .shape = HitShape::Ring, .from = 1.4, .until = 2.2, .reach = 8.0, .damage = 12,
     .toxin = 25, .gas = true},
}};

constexpr std::array<SpoilDef, 3> kSpoils{{{"mask_filter", 3}, {"cloth", 8}, {"battery", 1}}};

} // namespace

constexpr BrawlerSheet kDecontamineur{
    .marker = "decontamineur",
    .model = "decontamineur",
    .species = 2,
    .shape = {.nose = 0.4, .tail = -0.6, .radius = 1.0, .height = 4.4, .stride = 0.5, .eye = 3.6, .elbowRoom = 1.4,
              .strikeRadius = 1.2, .strikeHeight = 4.8, .floor = 4.0},
    .arena = {.ahead = 8.3, .halfLength = 13.3, .halfWidth = 9.3, .below = 1.0, .above = 6.0},
    .health = 520,
    .healthPerExtraPlayer = 260,
    .wakeDistance = 16.0,
    .giveUpRadius = 40.0,
    .walkSpeed = 1.5,
    .turnSpeed = 95.0,
    .keepAway = 2.4,
    .openLoops = 2,
    .pauseSeconds = 0.7,
    .weak = {.yaw = 180.0, .cone = 65.0, .always = true},
    .armor = 0.45,
    .resistances = {0.0, -0.2, 0.1, 0.1},
    .ram = {.speed = 6.5, .ahead = 2.0, .half = 1.2, .damage = 28},
    .moves = kMoves,
    .attacks = kAttacks,
    .blows = kBlows,
    .spoils = kSpoils,
};

} // namespace odyssee::server::sheets
