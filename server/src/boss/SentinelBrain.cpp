#include "boss/SentinelBrain.hpp"

#include "boss/BossMotion.hpp"
#include "boss/BossSenses.hpp"
#include "boss/SentinelAttacks.hpp"

#include <algorithm>
#include <array>
#include <cmath>

namespace odyssee::server {

namespace {

constexpr double kWakeDistance = 28.0;
constexpr double kPauseSeconds = 0.8;
constexpr double kFuriousPauseSeconds = 0.3; ///< sous 40 % de vie, elle enchaîne
constexpr double kWalkTurn = 70.0;           ///< degrés par seconde
constexpr double kAimTurn = 80.0;
constexpr double kFacing = 12.0 * kDegree;   ///< assez en face pour attaquer
constexpr double kLongestCharge = 32.0;
constexpr double kChargeOvershoot = 7.0; ///< elle dépasse sa cible : trop lourde pour s'arrêter
constexpr std::uint32_t kAttacksBeforeVent = 3;
constexpr std::uint32_t kVentTicks = 3 * lengthOf(SentinelMove::Vent);
constexpr std::uint32_t kLostTicks = toTicks(1.5);
constexpr std::uint32_t kAloneTicks = toTicks(6.0);
constexpr std::uint32_t kReturnTicks = toTicks(60.0);

double distanceTo(const Sentinel& boss, const Spot& spot) {
    return flatDistance(boss.at, spot);
}

void rest(Sentinel& boss) {
    boss.play(SentinelMove::Idle);
    boss.pauseTicks = toTicks(boss.isFurious() ? kFuriousPauseSeconds : kPauseSeconds);
}

// --- Quoi faire ensuite -------------------------------------------------------------------------

void beginAttack(Sentinel& boss, SentinelMove attack) {
    boss.lastAttack = attack;
    ++boss.attacksSinceVent;
    if (attack == SentinelMove::Charge) {
        boss.play(SentinelMove::ChargeWindup);
        return;
    }
    boss.play(attack);
}

/// Une attaque qui convient à cette distance, rarement deux fois la même ; Walk si elle est trop loin.
SentinelMove chooseAttack(Sentinel& boss, double distance) {
    struct Choice {
        SentinelMove attack;
        double weight;
    };
    std::array<Choice, 3> choices{{{SentinelMove::Slam, distance < 9.0 ? 6.0 : 0.0},
                                   {SentinelMove::Burst, distance > 6.0 && distance < 45.0 ? 3.0 : 0.0},
                                   {SentinelMove::Charge, distance > 10.0 && distance < 28.0 ? 3.0 : 0.0}}};
    double total = 0.0;
    for (Choice& choice : choices) {
        choice.weight *= choice.attack == boss.lastAttack ? 0.3 : 1.0;
        total += choice.weight;
    }
    double drawn = std::uniform_real_distribution<double>(0.0, total)(boss.dice);
    for (const Choice& choice : choices) {
        if (choice.weight > 0.0 && drawn <= choice.weight) {
            return choice.attack;
        }
        drawn -= choice.weight;
    }
    return SentinelMove::Walk;
}

/// Décide au repos, face à sa cible : surchauffer, chercher, attaquer ou avancer.
void decide(Sentinel& boss) {
    if (boss.stunned || boss.attacksSinceVent >= kAttacksBeforeVent) {
        boss.stunned = false;
        boss.attacksSinceVent = 0;
        boss.play(SentinelMove::VentOpen);
        return;
    }
    if (boss.unseenTicks > kLostTicks && boss.lastAttack != SentinelMove::Search) {
        boss.lastAttack = SentinelMove::Search;
        boss.play(SentinelMove::Search);
        return;
    }
    if (boss.unseenTicks > kLostTicks) {
        boss.play(SentinelMove::Walk);
        return;
    }
    const SentinelMove next = boss.spotted ? SentinelMove::Burst
                                           : chooseAttack(boss, distanceTo(boss, boss.lastSeen));
    boss.spotted = false;
    if (next == SentinelMove::Walk) {
        boss.play(next);
        return;
    }
    beginAttack(boss, next);
}

bool isFacing(const Sentinel& boss, const Spot& spot) {
    return std::abs(turnBetween(boss.yaw, headingTo(boss.at, spot))) < kFacing;
}

// --- Chaque mouvement ---------------------------------------------------------------------------

void sleep(Sentinel& boss, std::span<const Fighter> fighters) {
    if (!isDisturbed(boss, fighters, kWakeDistance)) {
        return;
    }
    const auto extra = static_cast<std::int32_t>(fighters.size()) - 1;
    boss.maxHealth = kSentinelHealth + kHealthPerExtraPlayer * extra;
    boss.health = boss.maxHealth;
    boss.lastQuarter = 4;
    boss.disturbed = false;
    boss.play(SentinelMove::Wake);
}

void idle(Sentinel& boss, std::span<const Fighter> fighters, const sim::Terrain& terrain) {
    if (boss.ticks < boss.pauseTicks) {
        return;
    }
    lookForTarget(boss, fighters, terrain);
    if (!isFacing(boss, boss.lastSeen) && !boss.stunned) {
        boss.play(SentinelMove::Walk); // elle se tourne en marchant, pas comme une toupie
        return;
    }
    decide(boss);
}

bool leavesArena(const Sentinel& boss, const Spot& next) {
    return flatDistance(boss.home, next) > kArenaRadius &&
           flatDistance(boss.home, next) > flatDistance(boss.home, boss.at);
}

bool goToward(Sentinel& boss, const Spot& goal, const sim::Terrain& terrain) {
    return walkToward(boss, goal, kWalkSpeed, kWalkTurn, terrain,
                      [&boss](const Spot& at, double) { return leavesArena(boss, at); });
}

/// Marche vers la dernière position connue ; dès qu'elle est en face, elle peut attaquer.
void walk(Sentinel& boss, std::span<const Fighter> fighters, const sim::Terrain& terrain) {
    const double distance = distanceTo(boss, boss.lastSeen);
    bool stuck = false;
    if (distance > 6.0) {
        stuck = !goToward(boss, boss.lastSeen, terrain);
    } else {
        turnToward(boss, headingTo(boss.at, boss.lastSeen), kWalkTurn);
    }
    const double left = std::abs(turnBetween(boss.yaw, headingTo(boss.at, boss.lastSeen)));
    if ((left < kFacing && boss.ticks >= toTicks(1.0)) || stuck || boss.ticks > toTicks(4.0)) {
        if (boss.unseenTicks > kLostTicks && distance < 7.0) {
            boss.lastAttack = SentinelMove::Idle; // arrivée, personne : elle peut chercher encore
        }
        lookForTarget(boss, fighters, terrain);
        decide(boss); // peut choisir de continuer à marcher : l'animation ne s'interrompt pas
    }
}

void windUpCharge(Sentinel& boss) {
    if (boss.ticks < toTicks(1.0)) { // ensuite le cap est pris : on peut s'écarter
        turnToward(boss, headingTo(boss.at, boss.lastSeen), kAimTurn);
    }
    if (boss.finished()) {
        boss.chargeLeft =
            std::min(kLongestCharge, distanceTo(boss, boss.lastSeen) + kChargeOvershoot);
        boss.play(SentinelMove::Charge);
    }
}

void charge(Sentinel& boss, const sim::Terrain& terrain) {
    boss.chargeLeft -= kChargeSpeed / kTickRate;
    const bool blocked = !stepForward(boss, kChargeSpeed, terrain);
    if (blocked) {
        boss.stunned = true; // lancée contre un mur : elle surchauffe
    }
    if (blocked || boss.chargeLeft <= 0.0 || leavesArena(boss, moved(boss.at, boss.yaw, 1.0)) || boss.alreadyHit != 0) {
        boss.play(SentinelMove::ChargeCrash);
    }
}

void aim(Sentinel& boss, double untilSeconds) {
    if (boss.ticks < toTicks(untilSeconds)) {
        turnToward(boss, headingTo(boss.at, boss.lastSeen), kAimTurn);
    }
}

void search(Sentinel& boss, std::span<const Fighter> fighters, const sim::Terrain& terrain) {
    for (const Fighter& fighter : fighters) {
        if (!boss.spotted && isInBeam(boss, fighter, terrain)) {
            boss.spotted = true;
            boss.target = fighter.id;
            boss.lastSeen = fighter.feet;
        }
    }
}

// --- Retour au calme ----------------------------------------------------------------------------

void fallAsleep(Sentinel& boss) {
    const auto dice = boss.dice;
    boss = sleepingSentinel(boss.home, boss.homeYaw, boss.id);
    boss.dice = dice;
}

/// Plus personne : elle rentre à pied, puis se rendort, réparée. Coincée, elle y est ramenée.
void goHome(Sentinel& boss, const sim::Terrain& terrain) {
    if (boss.move != SentinelMove::Walk) {
        boss.play(SentinelMove::Walk);
    }
    if (distanceTo(boss, boss.home) < 1.5 || boss.aloneTicks > kAloneTicks + kReturnTicks) {
        fallAsleep(boss);
        return;
    }
    (void)goToward(boss, boss.home, terrain);
}

/// Fin des mouvements qui se jouent d'un bout à l'autre.
void finish(Sentinel& boss) {
    switch (boss.move) {
    case SentinelMove::VentOpen:
        boss.play(SentinelMove::Vent);
        break;
    case SentinelMove::Vent:
        boss.play(SentinelMove::VentClose);
        break;
    default:
        rest(boss);
    }
}

/// Lancée, en train de s'éveiller ou réacteur ouvert (le moment de frapper), rien ne l'interrompt.
bool canFlinch(SentinelMove move) {
    return move == SentinelMove::Idle || move == SentinelMove::Walk ||
           move == SentinelMove::Burst || move == SentinelMove::Slam ||
           move == SentinelMove::Search;
}

void act(Sentinel& boss, std::span<const Fighter> fighters, const sim::Terrain& terrain) {
    switch (boss.move) {
    case SentinelMove::Idle:
        return idle(boss, fighters, terrain);
    case SentinelMove::Walk:
        return walk(boss, fighters, terrain);
    case SentinelMove::ChargeWindup:
        return windUpCharge(boss);
    case SentinelMove::Charge:
        return charge(boss, terrain);
    case SentinelMove::Burst:
        aim(boss, kBurstStart - 0.3);
        break;
    case SentinelMove::Slam:
        aim(boss, kSlamImpact - 0.5);
        break;
    case SentinelMove::Search:
        search(boss, fighters, terrain);
        break;
    default:
        break;
    }
    const std::uint32_t length = boss.move == SentinelMove::Vent ? kVentTicks : lengthOf(boss.move);
    if (boss.ticks >= length) {
        finish(boss);
    }
}

} // namespace

Sentinel sleepingSentinel(const Spot& home, double yaw, net::EntityId id) {
    Sentinel boss;
    boss.id = id;
    boss.home = home;
    boss.homeYaw = yaw;
    boss.at = home;
    boss.yaw = yaw;
    boss.lastSeen = home;
    return boss;
}

void thinkSentinel(Sentinel& boss, std::span<const Fighter> fighters, const sim::Terrain& terrain) {
    ++boss.ticks;
    if (boss.move == SentinelMove::Death) {
        return;
    }
    if (boss.move == SentinelMove::Asleep) {
        sleep(boss, fighters);
        return;
    }
    boss.aloneTicks = isAlone(boss, fighters, kGiveUpRadius) ? boss.aloneTicks + 1 : 0;
    const bool calm = boss.move == SentinelMove::Idle || boss.move == SentinelMove::Walk;
    if (calm && boss.aloneTicks > kAloneTicks) {
        goHome(boss, terrain);
        return;
    }
    watchTarget(boss, fighters, terrain);
    act(boss, fighters, terrain);
    makeRoom(boss, terrain);
}

void hurtSentinel(Sentinel& boss, std::int32_t damage, net::PlayerId player) {
    if (boss.move == SentinelMove::Asleep) {
        boss.disturbed = true; // le premier coup la réveille, sans plus
        return;
    }
    boss.health = std::max(0, boss.health - damage);
    if (boss.health == 0) {
        boss.play(SentinelMove::Death);
        return;
    }
    if (boss.unseenTicks > kLostTicks) {
        boss.target = player; // un coup venu de nulle part : elle se retourne
    }
    const auto quarter = static_cast<std::uint8_t>((boss.health * 4 + boss.maxHealth - 1) / boss.maxHealth);
    if (quarter < boss.lastQuarter) {
        boss.lastQuarter = quarter;
        if (canFlinch(boss.move)) {
            boss.play(SentinelMove::Flinch);
        }
    }
}

} // namespace odyssee::server
