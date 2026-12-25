// La Mère des marais (zone 3) : enracinée, douze mètres. Elle fauche, écrase, souffle ses spores. Quand ses poches
// enflent, les crever l'oblige à ouvrir sa cage : le cœur est là. Sinon, un nuage de gaz (docs/BOSS.md).
#include "boss/sheets/Sheets.hpp"

namespace odyssee::server::sheets {

namespace {

enum : std::uint8_t { Sweep = common_move::FirstAttack, Smash, Breath, Pods, Scream };

constexpr std::array<MoveDef, 14> kMoves{{{"endormie", 6.0}, {"reveil", 5.0}, {"repos", 8.0},
    {"tourne", 2.0}, {"ouvre_debut", 1.6}, {"ouverte", 2.0}, {"ouvre_fin", 1.4}, {"touchee", 1.0},
    {"mort", 8.0}, {"fauche", 3.4}, {"ecrase", 4.0}, {"souffle", 5.4}, {"poches", 4.4}, {"cri", 5.0}}};

constexpr std::array<BossAttackDef, 5> kAttacks{{
    {.move = Sweep, .near = 0.0, .far = 9.5, .weight = 5.0, .aimUntil = 0.9},
    {.move = Smash, .near = 3.0, .far = 42.0, .weight = 3.0, .aimUntil = 1.1},
    {.move = Breath, .near = 5.0, .far = 27.0, .weight = 3.0, .aimUntil = 1.0},
    {.move = Pods, .near = 0.0, .far = 18.0, .weight = 2.5, .anywhere = true, .breakDamage = 60, .breakUntil = 2.2},
    {.move = Scream, .near = 0.0, .far = 30.0, .weight = 3.0, .anywhere = true, .furiousOnly = true},
}};

constexpr std::array<BossBlowDef, 8> kBlows{{
    // Le grand bras griffu rase le sol, de sa droite à sa gauche.
    {.move = Sweep, .shape = HitShape::Cone, .from = 1.25, .until = 1.75, .reach = 9.0, .half = 18.0,
     .yawFrom = 70.0, .yawTo = -70.0, .damage = 30, .push = 8.0, .lift = 3.0, .jumpable = true},
    // Les deux poings, puis trois racines qui filent sous terre.
    {.move = Smash, .shape = HitShape::Disk, .from = 1.45, .ahead = 5.5, .reach = 3.4, .damage = 45,
     .push = 7.0, .lift = 4.0},
    {.move = Smash, .shape = HitShape::Runner, .from = 1.6, .until = 2.9, .ahead = 9.0, .reach = 38.0,
     .half = 1.3, .yawFrom = -26.0, .damage = 25, .push = 3.0, .lift = 5.0},
    {.move = Smash, .shape = HitShape::Runner, .from = 1.6, .until = 2.9, .ahead = 9.0, .reach = 38.0,
     .half = 1.3, .yawFrom = 0.0, .damage = 25, .push = 3.0, .lift = 5.0},
    {.move = Smash, .shape = HitShape::Runner, .from = 1.6, .until = 2.9, .ahead = 9.0, .reach = 38.0,
     .half = 1.3, .yawFrom = 26.0, .damage = 25, .push = 3.0, .lift = 5.0},
    {.move = Breath, .shape = HitShape::Cone, .from = 1.4, .until = 4.2, .reach = 24.0, .half = 11.0,
     .yawFrom = -38.0, .yawTo = 38.0, .damage = 4, .toxin = 4, .everyTicks = 4, .gas = true},
    {.move = Pods, .shape = HitShape::Ring, .from = 2.2, .until = 3.3, .reach = 17.0, .damage = 15,
     .toxin = 30, .gas = true},
    {.move = Scream, .shape = HitShape::Ring, .from = 1.6, .until = 3.0, .ahead = 0.0, .reach = 28.0,
     .damage = 22, .push = 4.0, .lift = 4.5, .jumpable = true},
}};

constexpr std::array<SpoilDef, 4> kSpoils{{{"mask_filter", 3}, {"cloth", 12}, {"fiber", 40}, {"bandage", 4}}};

} // namespace

constexpr BrawlerSheet kMere{
    .marker = "mere_des_marais",
    .model = "mere_des_marais",
    .species = 1,
    .shape = {.nose = 1.2, .tail = 0.0, .radius = 3.4, .height = 12.0, .stride = 1.0, .eye = 8.0, .elbowRoom = 3.6,
              .strikeRadius = 4.0, .strikeHeight = 12.0},
    .arena = {.ahead = 0.0, .halfLength = 41.6},
    .health = 900,
    .healthPerExtraPlayer = 550,
    .wakeDistance = 26.0,
    .walkSpeed = 0.0,
    .turnSpeed = 55.0,
    .openLoops = 3,
    .pauseSeconds = 1.0,
    .weak = {.yaw = 0.0, .cone = 80.0},
    .armor = 0.25,
    .resistances = {0.35, -0.25, 0.25, 0.25},
    .ram = {},
    .moves = kMoves,
    .attacks = kAttacks,
    .blows = kBlows,
    .spoils = kSpoils,
};

} // namespace odyssee::server::sheets
