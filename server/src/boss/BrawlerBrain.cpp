#include "boss/BrawlerBrain.hpp"

#include "boss/BossMotion.hpp"
#include "boss/BossSenses.hpp"

#include <algorithm>
#include <cmath>
#include <vector>

namespace odyssee::server {

namespace {

constexpr double kFacing = 14.0 * kDegree;     ///< assez en face pour attaquer
constexpr double kChargeOvershoot = 6.0;       ///< il dépasse sa cible : trop lancé pour s'arrêter
constexpr double kLongestCharge = 34.0;
constexpr double kStunningRun = 3.0;           ///< lancé sur moins que ça, un mur ne le sonne pas
constexpr double kFuriousPause = 0.4;          ///< part de sa pause, quand il enchaîne
constexpr double kRepeated = 0.25;             ///< rarement deux fois la même attaque
constexpr std::uint32_t kLostTicks = toTicks(1.5);
constexpr std::uint32_t kAloneTicks = toTicks(6.0);
constexpr std::uint32_t kReturnTicks = toTicks(60.0);
constexpr std::uint32_t kOutrunTicks = toTicks(1.3);

double distanceToTarget(const Brawler& boss) {
    return flatDistance(boss.at, boss.lastSeen);
}

double offTarget(const Brawler& boss) {
    return std::abs(turnBetween(boss.yaw, headingTo(boss.at, boss.lastSeen)));
}

void rest(Brawler& boss) {
    boss.play(common_move::Idle);
    boss.pauseTicks = toTicks(boss.sheet->pauseSeconds * (boss.isFurious() ? kFuriousPause : 1.0));
}

void open(Brawler& boss) {
    boss.stunned = false;
    boss.attacksSinceOpen = 0;
    boss.play(common_move::OpenStart);
}

// --- Quoi faire ensuite -------------------------------------------------------------------------

double weightOf(const Brawler& boss, const BossAttackDef& attack, double distance) {
    const bool facing = attack.anywhere || offTarget(boss) < kFacing;
    const bool fits = facing && distance >= attack.near && distance <= attack.far &&
                      (!attack.furiousOnly || boss.isFurious());
    return fits ? attack.weight * (&attack == boss.attack ? kRepeated : 1.0) : 0.0;
}

/// Une attaque qui convient à cette distance ; nullptr si aucune ne porte.
const BossAttackDef* chooseAttack(Brawler& boss, double distance) {
    const auto& attacks = boss.sheet->attacks;
    std::vector<double> weights;
    double total = 0.0;
    for (const BossAttackDef& attack : attacks) {
        weights.push_back(weightOf(boss, attack, distance));
        total += weights.back();
    }
    if (total <= 0.0) {
        return nullptr;
    }
    std::discrete_distribution<std::size_t> pick(weights.begin(), weights.end());
    return &attacks[pick(boss.dice)];
}

/// Au repos, face à sa cible : s'ouvrir, attaquer ou avancer.
void decide(Brawler& boss) {
    if (boss.stunned || boss.attacksSinceOpen >= boss.sheet->attacksBeforeOpen) {
        open(boss);
        return;
    }
    const bool lost = boss.unseenTicks > kLostTicks;
    const BossAttackDef* attack = lost ? nullptr : chooseAttack(boss, distanceToTarget(boss));
    if (attack == nullptr) {
        boss.play(common_move::Walk);
        return;
    }
    boss.attack = attack;
    boss.hurtInAttack = 0;
    ++boss.attacksSinceOpen;
    boss.play(attack->move);
}

// --- Chaque mouvement ---------------------------------------------------------------------------

void sleep(Brawler& boss, std::span<const Fighter> fighters) {
    if (!isDisturbed(boss, fighters, boss.sheet->wakeDistance)) {
        return;
    }
    const auto extra = std::max(0, static_cast<std::int32_t>(fighters.size()) - 1);
    boss.maxHealth = boss.sheet->health + boss.sheet->healthPerExtraPlayer * extra;
    boss.health = boss.maxHealth;
    boss.lastQuarter = 4;
    boss.disturbed = false;
    boss.play(common_move::Wake);
}

void idle(Brawler& boss, std::span<const Fighter> fighters, const sim::Terrain& terrain) {
    if (boss.ticks < boss.pauseTicks) {
        return;
    }
    lookForTarget(boss, fighters, terrain);
    if (offTarget(boss) > kFacing && !boss.stunned) {
        boss.play(common_move::Walk);
        return;
    }
    decide(boss);
}

/// De combien (m) son corps dépasse de son arène, en `at` à ce cap ; 0 : il y tient.
double overflow(const Brawler& boss, const Spot& at, double yaw) {
    const ArenaDef& arena = boss.sheet->arena;
    const Spot center = moved(boss.home, boss.homeYaw, arena.ahead);
    double most = 0.0;
    for (const double end : {boss.shape.nose, boss.shape.tail}) {
        const Spot tip = moved(at, yaw, end);
        const double away = flatDistance(center, tip);
        const double off = headingTo(center, tip) - boss.homeYaw;
        const bool round = arena.halfWidth <= 0.0;
        const double along = round ? away - arena.halfLength : std::abs(std::cos(off)) * away - arena.halfLength;
        const double aside = round ? along : std::abs(std::sin(off)) * away - arena.halfWidth;
        most = std::max({most, along + boss.shape.radius, aside + boss.shape.radius});
    }
    return most;
}

/// Vrai si ce pas l'en ferait sortir davantage : dehors, il peut toujours rentrer.
bool leavesArena(const Brawler& boss, const Spot& at, double yaw) {
    const double out = overflow(boss, at, yaw);
    return out > 0.0 && out >= overflow(boss, boss.at, boss.yaw);
}

bool goToward(Brawler& boss, const Spot& goal, const sim::Terrain& terrain) {
    return walkToward(boss, goal, boss.sheet->walkSpeed, boss.sheet->turnSpeed, terrain,
                      [&boss](const Spot& at, double yaw) { return leavesArena(boss, at, yaw); });
}

/// Assez près, ou enraciné : il se contente de se tourner.
bool turnsOnly(const Brawler& boss) {
    return boss.sheet->walkSpeed <= 0.0 || distanceToTarget(boss) <= boss.sheet->keepAway;
}

/// Avance vers la dernière position connue ; dès qu'il est en face, il peut attaquer.
void walk(Brawler& boss, std::span<const Fighter> fighters, const sim::Terrain& terrain) {
    bool stuck = false;
    if (turnsOnly(boss)) {
        turnToward(boss, headingTo(boss.at, boss.lastSeen), boss.sheet->turnSpeed);
    } else {
        stuck = !goToward(boss, boss.lastSeen, terrain);
    }
    const double left = offTarget(boss);
    const bool ready = left < kFacing && boss.ticks >= toTicks(0.6);
    const bool outrun = left > kFacing && boss.ticks > kOutrunTicks; // on lui tourne autour
    if (ready || stuck || outrun) {
        lookForTarget(boss, fighters, terrain);
        decide(boss); // peut choisir de continuer : l'animation ne s'interrompt pas
    }
}

void aim(Brawler& boss) {
    if (boss.attack != nullptr && boss.move == boss.attack->move &&
        boss.ticks < toTicks(boss.attack->aimUntil)) {
        turnToward(boss, headingTo(boss.at, boss.lastSeen), boss.sheet->turnSpeed);
    }
}

void beginRun(Brawler& boss) {
    boss.chargeLeft = std::min(kLongestCharge, distanceToTarget(boss) + kChargeOvershoot);
    boss.play(static_cast<std::uint8_t>(boss.attack->move + 1));
}

/// La course d'une charge : jusqu'au bout, jusqu'à quelqu'un, ou jusqu'à un mur, qui le sonne.
void run(Brawler& boss, const sim::Terrain& terrain) {
    const double speed = boss.sheet->ram.speed;
    boss.chargeLeft -= speed / kTickRate;
    const bool edge = leavesArena(boss, moved(boss.at, boss.yaw, speed / kTickRate), boss.yaw);
    const bool blocked = !edge && !stepForward(boss, speed, terrain);
    if (blocked && boss.ticks * speed / kTickRate > kStunningRun) {
        boss.stunned = true;
    }
    if (blocked || edge || boss.chargeLeft <= 0.0 || boss.alreadyHit[0] != 0) {
        boss.play(static_cast<std::uint8_t>(boss.attack->move + 2));
    }
}

// --- Retour au calme ----------------------------------------------------------------------------

void fallAsleep(Brawler& boss) {
    const auto dice = boss.dice;
    boss = sleepingBrawler(*boss.sheet, boss.home, boss.homeYaw, boss.id);
    boss.dice = dice;
}

/// Plus personne : il rentre, puis se rendort, réparé. Coincé, il y est ramené.
void goHome(Brawler& boss, const sim::Terrain& terrain) {
    if (boss.move != common_move::Walk) {
        boss.play(common_move::Walk);
    }
    const bool rooted = boss.sheet->walkSpeed <= 0.0;
    const bool back = rooted || flatDistance(boss.at, boss.home) < 1.5;
    if (back) {
        const double left = turnToward(boss, boss.homeYaw, boss.sheet->turnSpeed);
        if (left < 0.01) {
            fallAsleep(boss);
        }
        return;
    }
    if (boss.aloneTicks > kAloneTicks + kReturnTicks) {
        fallAsleep(boss);
        return;
    }
    (void)goToward(boss, boss.home, terrain);
}

/// Fin d'un mouvement qui se joue d'un bout à l'autre.
void finish(Brawler& boss) {
    const bool windUp = boss.attack != nullptr && boss.attack->charge && boss.move == boss.attack->move;
    if (windUp) {
        beginRun(boss);
    } else if (boss.move == common_move::OpenStart) {
        boss.play(common_move::Open);
    } else if (boss.move == common_move::Open) {
        boss.play(common_move::OpenEnd);
    } else {
        rest(boss);
    }
}

bool isRunning(const Brawler& boss) {
    return boss.attack != nullptr && boss.attack->charge && boss.move == boss.attack->move + 1;
}

void act(Brawler& boss, std::span<const Fighter> fighters, const sim::Terrain& terrain) {
    if (boss.move == common_move::Idle) {
        return idle(boss, fighters, terrain);
    }
    if (boss.move == common_move::Walk) {
        return walk(boss, fighters, terrain);
    }
    if (isRunning(boss)) {
        return run(boss, terrain);
    }
    aim(boss);
    const std::uint32_t loops = boss.move == common_move::Open ? boss.sheet->openLoops : 1;
    if (boss.ticks >= loops * boss.sheet->ticksOf(boss.move)) {
        finish(boss);
    }
}

/// Vrai si ces dégâts viennent de faire avorter son attaque.
bool isBroken(Brawler& boss, std::int32_t damage) {
    const BossAttackDef* attack = boss.attack;
    if (attack == nullptr || attack->breakDamage == 0 || boss.move != attack->move ||
        boss.ticks >= toTicks(attack->breakUntil)) {
        return false;
    }
    boss.hurtInAttack += damage;
    return boss.hurtInAttack >= attack->breakDamage;
}

/// Lancé, en train de s'éveiller ou ouvert (le moment de frapper), rien ne l'interrompt.
bool canFlinch(const Brawler& boss) {
    return boss.move == common_move::Idle || boss.move == common_move::Walk ||
           (boss.move >= common_move::FirstAttack && !isRunning(boss));
}

} // namespace

Brawler sleepingBrawler(const BrawlerSheet& sheet, const Spot& home, double yaw, net::EntityId id) {
    Brawler boss;
    boss.sheet = &sheet;
    boss.shape = sheet.shape;
    boss.id = id;
    boss.home = home;
    boss.homeYaw = yaw;
    boss.at = home;
    boss.yaw = yaw;
    boss.lastSeen = home;
    return boss;
}

void thinkBrawler(Brawler& boss, std::span<const Fighter> fighters, const sim::Terrain& terrain) {
    ++boss.ticks;
    if (boss.move == common_move::Death) {
        return;
    }
    if (boss.move == common_move::Asleep) {
        sleep(boss, fighters);
        return;
    }
    const bool alone = isAlone(boss, fighters, boss.sheet->giveUpRadius);
    boss.aloneTicks = alone ? boss.aloneTicks + 1 : 0;
    const bool calm = boss.move == common_move::Idle || boss.move == common_move::Walk;
    if (calm && boss.aloneTicks > kAloneTicks) {
        goHome(boss, terrain);
        return;
    }
    watchTarget(boss, fighters, terrain);
    act(boss, fighters, terrain);
    if (boss.sheet->walkSpeed > 0.0) {
        makeRoom(boss, terrain);
    }
}

void hurtBrawler(Brawler& boss, std::int32_t damage, net::PlayerId player) {
    if (boss.move == common_move::Asleep) {
        boss.disturbed = true; // le premier coup le réveille, sans plus
        return;
    }
    boss.health = std::max(0, boss.health - damage);
    if (boss.health == 0) {
        boss.play(common_move::Death);
        return;
    }
    if (boss.unseenTicks > kLostTicks) {
        boss.target = player; // un coup venu de nulle part : il se retourne
    }
    if (isBroken(boss, damage)) {
        open(boss);
        return;
    }
    const auto quarter = static_cast<std::uint8_t>((boss.health * 4 + boss.maxHealth - 1) / boss.maxHealth);
    if (quarter < boss.lastQuarter) {
        boss.lastQuarter = quarter;
        if (canFlinch(boss)) {
            boss.play(common_move::Flinch);
        }
    }
}

} // namespace odyssee::server
