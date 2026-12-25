// La Sentinelle des Portes (docs/BOSS.md) : ses mouvements, ses coups, et comment on y échappe.
#include "GameWorld.hpp"
#include "boss/SentinelAttacks.hpp"
#include "boss/SentinelBrain.hpp"
#include "boss/WaitingBoss.hpp"
#include "boss/WeaponStrike.hpp"

#include "odyssee/sim/ObstacleTerrain.hpp"

#include <doctest/doctest.h>

#include <algorithm>
#include <fstream>
#include <map>
#include <set>
#include <sstream>
#include <string>
#include <vector>

using namespace odyssee;
using namespace odyssee::server;

namespace {

const sim::FlatTerrain kFlat{0};

Sentinel awake(SentinelMove move) {
    Sentinel boss = sleepingSentinel({0, 0, 0}, 0.0, net::kFirstBossEntity);
    boss.health = boss.maxHealth = kSentinelHealth;
    boss.target = net::PlayerId{0};
    boss.play(move);
    return boss;
}

Fighter at(double x, double y, double z = 0.0) {
    return {0, {x, y, z}, z == 0.0, false};
}

/// Joue le mouvement en cours, joueur immobile, et compte les PV perdus.
std::uint32_t damageDuring(Sentinel boss, const Fighter& fighter,
                           const sim::Terrain& terrain = kFlat) {
    const SentinelMove move = boss.move;
    std::uint32_t total = 0;
    while (boss.move == move && boss.ticks < 400) {
        thinkSentinel(boss, {&fighter, 1}, terrain);
        for (const Blow& blow : sentinelBlows(boss, {&fighter, 1}, terrain)) {
            total += blow.damage;
        }
    }
    return total;
}

sim::PlayerState standing(double x, double y, double yawDegrees) {
    sim::PlayerState player;
    player.position = toUnits({x, y, 0});
    player.yaw = net::quantizeYaw(static_cast<float>(yawDegrees));
    return player;
}

constexpr data::AttackDef kCrowbar{16, data::DamageType::Blunt, 200, 770, 1, std::nullopt};

} // namespace

TEST_CASE("Boss : les mouvements du serveur sont ceux du modèle animé") {
    std::ifstream file(ODYSSEE_SOURCE_DIR "/art/exports/boss/sentinelle.json");
    REQUIRE(file);
    std::vector<std::pair<std::string, double>> found;
    std::map<std::string, double> events; // « mouvement.événement » : premier instant
    std::string line;
    while (std::getline(file, line)) {
        const auto open = line.find('"');
        const auto close = line.find('"', open + 1);
        if (open == std::string::npos) {
            continue;
        }
        const std::string key = line.substr(open + 1, close - open - 1);
        const std::string value = line.substr(std::min(line.size(), close + 2));
        if (open == 1) {
            found.emplace_back(key, 0.0);
        } else if (key == "seconds") {
            found.back().second = std::stod(value);
        } else if (open == 3 && value.find_first_of("0123456789") != std::string::npos) {
            events[found.back().first + "." + key] = std::stod(value);
        }
    }
    REQUIRE(found.size() == kSentinelMoves.size());
    for (std::size_t i = 0; i < found.size(); ++i) {
        CHECK(found[i].first == kSentinelMoves[i].name);
        CHECK(found[i].second == doctest::Approx(kSentinelMoves[i].seconds));
    }
    CHECK(events["rafale.tir_debut"] == doctest::Approx(kBurstStart));
    CHECK(events["rafale.tir_fin"] == doctest::Approx(kBurstEnd));
    CHECK(events["coup_bouclier.impact"] == doctest::Approx(kSlamImpact));
    CHECK(events["surchauffe_debut.ouvre"] == doctest::Approx(kVentOpens));
}

TEST_CASE("Boss : elle dort, s'éveille quand on approche, et se rendort si on part") {
    Sentinel boss = sleepingSentinel({0, 0, 0}, 0.0, net::kFirstBossEntity);
    Fighter player = at(50, 0);
    for (int i = 0; i < 100; ++i) {
        thinkSentinel(boss, {&player, 1}, kFlat);
    }
    CHECK(boss.move == SentinelMove::Asleep);

    player = at(20, 0);
    thinkSentinel(boss, {&player, 1}, kFlat);
    CHECK(boss.move == SentinelMove::Wake);
    CHECK(boss.health == kSentinelHealth);

    for (int i = 0; i < 20 * 60; ++i) {
        thinkSentinel(boss, {}, kFlat);
    }
    CHECK(boss.move == SentinelMove::Asleep);
    CHECK(flatDistance(boss.at, boss.home) == doctest::Approx(0.0));
}

TEST_CASE("Boss : plus on est nombreux, plus elle tient") {
    Sentinel boss = sleepingSentinel({0, 0, 0}, 0.0, net::kFirstBossEntity);
    const std::array<Fighter, 2> pair{at(20, 0), Fighter{1, {22, 0, 0}, true, false}};
    thinkSentinel(boss, pair, kFlat);
    CHECK(boss.maxHealth == kSentinelHealth + kHealthPerExtraPlayer);
}

TEST_CASE("Boss : le coup de bouclier écrase, son onde se saute") {
    CHECK(damageDuring(awake(SentinelMove::Slam), at(4, 0)) == kSlamDamage);
    CHECK(damageDuring(awake(SentinelMove::Slam), at(12, 0)) == kWaveDamage);
    CHECK(damageDuring(awake(SentinelMove::Slam), at(12, 0, 0.8)) == 0); // en l'air
    CHECK(damageDuring(awake(SentinelMove::Slam), at(25, 0)) == 0);      // trop loin
}

TEST_CASE("Boss : la rafale touche en face, pas derrière un mur") {
    Sentinel boss = awake(SentinelMove::Burst);
    boss.lastSeen = {20, 0, 0};
    const auto exposed = damageDuring(boss, at(20, 0));
    CHECK(exposed >= 2 * kBulletDamage);
    CHECK(exposed < 60);

    sim::ObstacleTerrain walled(kFlat, 0);
    walled.setObstacles({{19 * 256, 0, 256, 0, 3 * 256}});
    CHECK(damageDuring(boss, at(20.8, 0), walled) == 0);
}

TEST_CASE("Boss : la charge percute, s'évite d'un pas de côté, et un mur la surchauffe") {
    Sentinel boss = awake(SentinelMove::Charge);
    boss.chargeLeft = 25.0;
    CHECK(damageDuring(boss, at(12, 0)) == kChargeDamage);
    CHECK(damageDuring(boss, at(12, 4)) == 0);

    sim::ObstacleTerrain walled(kFlat, 0);
    walled.setObstacles({{15 * 256, 0, 512, 0, 6 * 256}});
    Fighter player = at(25, 0);
    std::set<SentinelMove> seen;
    for (int i = 0; i < 200; ++i) {
        thinkSentinel(boss, {&player, 1}, walled);
        seen.insert(boss.move);
    }
    CHECK(boss.at.x < 14.0);
    CHECK(seen.contains(SentinelMove::Vent));
}

TEST_CASE("Boss : le blindage protège, le réacteur ouvert non, le bouclier arrête tout") {
    const auto closed = strikeSentinel(awake(SentinelMove::Idle), standing(3, 0, 180), kCrowbar, kFlat);
    const auto open = strikeSentinel(awake(SentinelMove::Vent), standing(3, 0, 180), kCrowbar, kFlat);
    const auto behind = strikeSentinel(awake(SentinelMove::Vent), standing(-3, 0, 0), kCrowbar, kFlat);
    const auto shield = strikeSentinel(awake(SentinelMove::Charge), standing(3, 0, 180), kCrowbar, kFlat);
    REQUIRE((closed && open && behind && shield));
    CHECK(open->kind == net::BossHitKind::Weak);
    CHECK(open->damage == closed->damage * 5);
    CHECK(behind->kind == net::BossHitKind::Armor);
    CHECK(shield->damage == 0);
    CHECK_FALSE(strikeSentinel(awake(SentinelMove::Idle), standing(3, 0, 0), kCrowbar, kFlat)); // de dos
    CHECK_FALSE(strikeSentinel(awake(SentinelMove::Idle), standing(6.5, 0, 180), kCrowbar, kFlat));
}

TEST_CASE("Boss : on tire là où on regarde") {
    const data::AttackDef pistol{30, data::DamageType::Bullet, 6000, 500, 1, data::ItemId{1}};
    auto shooter = standing(30, 0, 180);
    CHECK(strikeSentinel(awake(SentinelMove::Idle), shooter, pistol, kFlat));
    shooter.pitch = net::quantizePitch(45.0f); // au-dessus d'elle
    CHECK_FALSE(strikeSentinel(awake(SentinelMove::Idle), shooter, pistol, kFlat));
    CHECK_FALSE(strikeSentinel(awake(SentinelMove::Idle), standing(30, 0, 170), pistol, kFlat));
}

TEST_CASE("Boss : un long combat varie ses attaques et reste dans l'arène") {
    Sentinel boss = sleepingSentinel({0, 0, 0}, 0.0, net::kFirstBossEntity);
    std::map<SentinelMove, int> times;
    double farthest = 0.0;
    SentinelMove last = boss.move;
    for (int tick = 0; tick < 20 * 300; ++tick) {
        const double around = tick * 0.004;
        const double away = 16.0 + 12.0 * std::sin(tick * 0.0023);
        const Fighter runner = at(away * std::cos(around), away * std::sin(around));
        thinkSentinel(boss, {&runner, 1}, kFlat);
        (void)sentinelBlows(boss, {&runner, 1}, kFlat);
        times[boss.move] += boss.move != last ? 1 : 0;
        last = boss.move;
        farthest = std::max(farthest, flatDistance(boss.home, boss.at));
    }
    for (const SentinelMove move : {SentinelMove::Burst, SentinelMove::Slam, SentinelMove::Charge,
                                    SentinelMove::Vent}) {
        CAPTURE(static_cast<int>(move));
        CHECK(times[move] >= 3);
    }
    CHECK(farthest <= kArenaRadius + 0.5);
}

TEST_CASE("Boss : sans couvert dans le champ, elle cherche ; vu par le faisceau, on est visé") {
    Sentinel boss = awake(SentinelMove::Search);
    const Fighter hidden = at(20, 0);
    while (boss.move == SentinelMove::Search) {
        thinkSentinel(boss, {&hidden, 1}, kFlat);
    }
    CHECK(boss.spotted);
}

namespace {

/// Un joueur (Nico) et une Sentinelle endormie à 20 m à l'ouest de lui, sur le sol plat.
GameWorld worldWithSentinel() {
    GameWorld world;
    auto loaded = data::Catalog::fromDirectory(ODYSSEE_SOURCE_DIR "/data");
    REQUIRE(loaded.catalog);
    world.useCatalog(std::move(*loaded.catalog));
    const std::array<ConnectedPlayer, 1> players{ConnectedPlayer{0, 1, "Nico"}};
    world.syncPlayers(players);
    world::Marker lair{world::MarkerKind::Boss, world.motionOf(0)->position, 0, "sentinelle_portes"};
    lair.position[0] -= 20 * 256;
    world.addBosses({&lair, 1});
    REQUIRE(world.bosses().size() == 1);
    return world;
}

bool seesBoss(const GameWorld& world) {
    const auto snapshot = world.snapshotFor(0, 1);
    return std::ranges::any_of(snapshot.entities, [](const net::EntityState& e) {
        return e.kind == net::EntityKind::Boss;
    });
}

} // namespace

TEST_CASE("Boss : immobile devant elle, on ne survit pas") {
    GameWorld world = worldWithSentinel();
    CHECK(seesBoss(world));
    std::uint32_t hurt = 0;
    bool shown = false;
    bool died = false;
    for (int tick = 0; tick < 20 * 90 && !died; ++tick) {
        world.step();
        for (const net::GameEvent& event : world.takeEvents(0)) {
            hurt += std::holds_alternative<net::PlayerHurt>(event) ? 1U : 0U;
            died = died || std::holds_alternative<net::PlayerDied>(event);
            const auto* status = std::get_if<net::BossStatus>(&event);
            shown = shown || (status && status->maxHealth == kSentinelHealth);
        }
    }
    CHECK(shown);
    CHECK(hurt > 0);
    CHECK(died);
}

TEST_CASE("Boss : au pistolet, elle finit par tomber et laisse un sac") {
    GameWorld world = worldWithSentinel();
    const auto pistol = world.catalog().findItem("pistol");
    const auto ammo = world.catalog().findItem("pistol_ammo");
    REQUIRE((pistol && ammo));
    world.giveItem(0, *pistol, 1);
    world.giveItem(0, *ammo, 150);

    std::uint32_t shots = 0;
    std::int32_t health = kSentinelHealth;
    net::Tick tick = 1;
    for (; tick < 20 * 180 && health > 0; ++tick) {
        world.setVitals(0, Vitals{}); // increvable, le temps de l'essai
        const Spot feet = toSpot(world.motionOf(0)->position);
        net::InputCommand aim;
        aim.yaw = toYawUnits(headingTo(feet, world.bosses().front().boss.at));
        aim.buttons = static_cast<std::uint16_t>(net::InputButton::Primary);
        world.receiveInputs(0, net::InputBatch{tick, {aim}});
        world.step();
        for (const net::GameEvent& event : world.takeEvents(0)) {
            shots += std::holds_alternative<net::WeaponFired>(event) ? 1U : 0U;
            if (const auto* status = std::get_if<net::BossStatus>(&event); status && status->maxHealth) {
                health = status->health;
            }
        }
    }
    CHECK(health == 0);
    CHECK(shots + countItem(*world.inventoryOf(0), *ammo) == 150); // une balle par tir
    for (std::uint32_t i = 0; i <= lengthOf(SentinelMove::Death); ++i) {
        world.step();
    }
    CHECK(world.bags().size() == 1);
    CHECK(seesBoss(world)); // sa carcasse reste un moment
}

TEST_CASE("Boss en attente : seuls ceux qui ont un corps sans combat sont posés, et vus de près") {
    CHECK_FALSE(waitingBossOf("sentinelle_portes").has_value()); // elle se combat déjà
    CHECK_FALSE(waitingBossOf("coeur_originel").has_value());    // pas encore de corps

    auto boss = waitingBossOf("decontamineur");
    REQUIRE(boss.has_value());
    boss->at = {100.0, 100.0, 0.0};

    std::vector<net::EntityState> entities;
    appendWaitingBoss(*boss, toUnits({120.0, 100.0, 0.0}), entities);
    REQUIRE(entities.size() == 1);
    CHECK((entities[0].flags >> net::kBossSpeciesShift) == 2);

    appendWaitingBoss(*boss, toUnits({900.0, 100.0, 0.0}), entities);
    CHECK(entities.size() == 1);
}
