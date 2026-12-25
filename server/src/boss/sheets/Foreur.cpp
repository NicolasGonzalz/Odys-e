// Le Foreur (mini-boss, zone 4) : une machine de mine seule sous la glace. Ses quatre piliers arrêtent sa charge et le
// sonnent ; son moteur, à l'arrière, est toujours brûlant et fragile, mais sa queue le garde (docs/BOSS.md).
#include "boss/sheets/Sheets.hpp"

namespace odyssee::server::sheets {

namespace {

enum : std::uint8_t { Drill = common_move::FirstAttack, Tail, Quake, ChargeWindup, Charge, ChargeCrash, Icefall };

constexpr std::array<MoveDef, 16> kMoves{{{"endormi", 6.0}, {"reveil", 4.4}, {"repos", 6.0},
    {"marche", 1.2}, {"ouvre_debut", 1.2}, {"ouvert", 2.0}, {"ouvre_fin", 1.2}, {"touche", 0.8},
    {"mort", 6.0}, {"foreuse", 3.0}, {"queue", 2.8}, {"seisme", 4.0}, {"charge_elan", 1.4}, {"charge", 0.8},
    {"charge_choc", 1.8}, {"eboulis", 4.8}}};

constexpr std::array<BossAttackDef, 5> kAttacks{{
    {.move = Drill, .near = 0.0, .far = 8.0, .weight = 4.0, .aimUntil = 1.0},
    {.move = Tail, .near = 0.0, .far = 8.0, .weight = 3.0, .anywhere = true},
    {.move = Quake, .near = 4.0, .far = 18.0, .weight = 2.5, .aimUntil = 0.6},
    {.move = ChargeWindup, .near = 7.0, .far = 32.0, .weight = 4.0, .aimUntil = 1.0, .charge = true},
    {.move = Icefall, .near = 0.0, .far = 30.0, .weight = 3.0, .anywhere = true, .furiousOnly = true},
}};

/// Une stalactite : même tableau que ICE dans godot/scripts/boss/driller_body.gd.
constexpr BossBlowDef ice(double from, double ahead, double aside) {
    return {.move = Icefall, .shape = HitShape::Disk, .from = from, .ahead = ahead, .aside = aside,
            .reach = 1.7, .damage = 26, .push = 2.0};
}

constexpr std::array<BossBlowDef, 12> kBlows{{
    {.move = Drill, .shape = HitShape::Disk, .from = 1.3, .until = 1.6, .ahead = 5.4, .reach = 2.0,
     .damage = 40, .push = 8.0, .lift = 3.0},
    // La queue fait un tour complet, de sa droite à sa gauche en passant par l'arrière.
    {.move = Tail, .shape = HitShape::Cone, .from = 1.1, .until = 1.7, .reach = 7.8, .half = 24.0,
     .yawFrom = 60.0, .yawTo = 300.0, .damage = 28, .push = 9.0, .lift = 3.0},
    {.move = Quake, .shape = HitShape::Disk, .from = 1.6, .ahead = 4.4, .reach = 2.0, .damage = 35,
     .push = 5.0, .lift = 4.0},
    {.move = Quake, .shape = HitShape::Ring, .from = 1.6, .until = 2.7, .ahead = 4.4, .reach = 17.0,
     .damage = 20, .push = 4.0, .lift = 4.0, .jumpable = true},
    ice(1.9, 5.0, 0.0), ice(2.1, 8.0, 4.0), ice(2.3, 8.0, -4.0), ice(2.5, 1.0, 6.5),
    ice(2.7, 1.0, -6.5), ice(2.9, 11.0, 0.5), ice(3.1, -6.5, 3.5), ice(3.3, -6.5, -3.5),
}};

constexpr std::array<SpoilDef, 4> kSpoils{{{"ingot", 10}, {"ore", 20}, {"gun_part", 2}, {"battery", 2}}};

} // namespace

constexpr BrawlerSheet kForeur{
    .marker = "foreur",
    .model = "foreur",
    .species = 4,
    .shape = {.nose = 2.0, .tail = -0.6, .radius = 2.3, .height = 5.2, .stride = 0.6, .eye = 3.3, .elbowRoom = 2.8,
              .strikeRadius = 2.7, .strikeHeight = 5.2, .floor = 6.0},
    .arena = {.ahead = -0.9, .halfLength = 17.2, .halfWidth = 15.2, .below = 1.0, .above = 10.5},
    .health = 800,
    .healthPerExtraPlayer = 380,
    .wakeDistance = 15.0,
    .giveUpRadius = 45.0,
    .walkSpeed = 2.4,
    .turnSpeed = 70.0,
    .keepAway = 5.2,
    .openLoops = 3,
    .pauseSeconds = 0.8,
    .weak = {.yaw = 180.0, .cone = 60.0, .always = true},
    .armor = 0.25,
    .resistances = {-0.2, 0.45, 0.1, 0.0},
    .ram = {.speed = 8.5, .ahead = 5.0, .half = 1.7, .damage = 38},
    .moves = kMoves,
    .attacks = kAttacks,
    .blows = kBlows,
    .spoils = kSpoils,
};

} // namespace odyssee::server::sheets
