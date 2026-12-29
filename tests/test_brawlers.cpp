// Les boss à fiche et leurs arènes (docs/BOSS.md) : la Mère des marais, le Décontamineur, le Fourgon, le Foreur.
#include "GameWorld.hpp"
#include "boss/BossLair.hpp"
#include "boss/BrawlerBlows.hpp"
#include "boss/BrawlerBrain.hpp"
#include "boss/SentinelAttacks.hpp"
#include "boss/WeaponStrike.hpp"

#include "odyssee/sim/ObstacleTerrain.hpp"

#include <doctest/doctest.h>

#include <algorithm>
#include <cmath>
#include <fstream>
#include <set>
#include <sstream>
#include <string>
#include <vector>

using namespace odyssee;
using namespace odyssee::server;

namespace {

const sim::FlatTerrain kFlat{0};

Fighter at(double x, double y, double z = 0.0) {
    return {0, {x, y, z}, z == 0.0, false};
}

Brawler awake(const BrawlerSheet& sheet, std::uint8_t move) {
    Brawler boss = sleepingBrawler(sheet, {0, 0, 0}, 0.0, net::kFirstBossEntity);
    boss.health = boss.maxHealth = sheet.health;
    boss.target = net::PlayerId{0};
    boss.play(move);
    return boss;
}

/// Joue ce mouvement sans que le boss décide, joueur immobile, et compte les PV perdus.
std::uint32_t damageDuring(const BrawlerSheet& sheet, std::uint8_t move, const Fighter& fighter,
                           const sim::Terrain& terrain = kFlat) {
    Brawler boss = awake(sheet, move);
    std::uint32_t total = 0;
    for (; !boss.finished(); ++boss.ticks) {
        for (const Blow& blow : brawlerBlows(boss, {&fighter, 1}, terrain)) {
            total += blow.damage;
        }
    }
    return total;
}

std::uint8_t moveNamed(const BrawlerSheet& sheet, std::string_view name) {
    const auto found = std::ranges::find(sheet.moves, name, &MoveDef::name);
    REQUIRE(found != sheet.moves.end());
    return static_cast<std::uint8_t>(found - sheet.moves.begin());
}

const BrawlerSheet& sheetOf(std::string_view marker) {
    const BrawlerSheet* sheet = brawlerSheetOf(marker);
    REQUIRE(sheet != nullptr);
    return *sheet;
}

GameWorld worldWith(std::string_view marker, double meters) {
    GameWorld world;
    auto loaded = data::Catalog::fromDirectory(ODYSSEE_SOURCE_DIR "/data");
    REQUIRE(loaded.catalog);
    world.useCatalog(std::move(*loaded.catalog));
    const std::array<ConnectedPlayer, 1> players{ConnectedPlayer{0, 1, "Nico"}};
    world.syncPlayers(players);
    world::Marker lair{world::MarkerKind::Boss, world.motionOf(0)->position, 0, std::string(marker)};
    lair.position[0] -= static_cast<std::int32_t>(meters * 256);
    world.addBosses({&lair, 1});
    return world;
}

} // namespace

TEST_CASE("Brawlers : chaque fiche est complète et suit son modèle animé") {
    for (const BrawlerSheet* sheet : brawlerSheets()) {
        CAPTURE(sheet->model);
        REQUIRE(sheet->moves.size() > common_move::FirstAttack);
        CHECK(sheet->moves.size() <= net::kBossMoveMask + 1U);
        CHECK(sheet->blows.size() <= kMaxBossBlows);
        CHECK(sheet->species <= net::kMaxBossSpecies);
        std::ifstream file(ODYSSEE_SOURCE_DIR "/art/exports/boss/" + std::string(sheet->model) + ".json");
        REQUIRE(file);
        std::vector<std::pair<std::string, double>> found;
        for (std::string line; std::getline(file, line);) {
            if (line.starts_with(" \"")) {
                found.emplace_back(line.substr(2, line.find('"', 2) - 2), 0.0);
            } else if (line.starts_with("  \"seconds\": ")) {
                found.back().second = std::stod(line.substr(13));
            }
        }
        REQUIRE(found.size() == sheet->moves.size());
        for (std::size_t i = 0; i < found.size(); ++i) {
            CHECK(found[i].first == sheet->moves[i].name);
            CHECK(found[i].second == doctest::Approx(sheet->moves[i].seconds));
        }
        for (const BossBlowDef& blow : sheet->blows) { // aucun coup après la fin de son mouvement
            CHECK(std::max(blow.from, blow.until) + 0.3 < sheet->moves[blow.move].seconds);
        }
    }
}

TEST_CASE("Brawlers : leurs coups portent là où on les voit, et s'évitent") {
    const BrawlerSheet& mere = sheetOf("mere_des_marais");
    CHECK(damageDuring(mere, moveNamed(mere, "fauche"), at(8, 0)) == 30);
    CHECK(damageDuring(mere, moveNamed(mere, "fauche"), at(8, 0, 0.8)) == 0); // sauté
    CHECK(damageDuring(mere, moveNamed(mere, "fauche"), at(-8, 0)) == 0);     // derrière elle
    CHECK(damageDuring(mere, moveNamed(mere, "ecrase"), at(6, 0)) == 45);
    CHECK(damageDuring(mere, moveNamed(mere, "ecrase"), at(25, 0)) == 25); // la racine du milieu
    CHECK(damageDuring(mere, moveNamed(mere, "ecrase"), at(25, 6)) == 0);  // entre deux racines
    CHECK(damageDuring(mere, moveNamed(mere, "souffle"), at(15, 0)) >= 8);

    const BrawlerSheet& truck = sheetOf("gardien_recrutement");
    const auto cannon = moveNamed(truck, "canon");
    CHECK(damageDuring(truck, cannon, at(15, 0)) >= 6);
    sim::ObstacleTerrain walled(kFlat, 0);
    walled.setObstacles({{13 * 256, 0, 400, 0, 3 * 256}});
    CHECK(damageDuring(truck, cannon, at(15, 0), walled) == 0);

    const BrawlerSheet& driller = sheetOf("foreur");
    CHECK(damageDuring(driller, moveNamed(driller, "queue"), at(-6, 0)) == 28);
    CHECK(damageDuring(driller, moveNamed(driller, "queue"), at(6.5, 0)) == 0); // devant : pas la queue
    CHECK(damageDuring(driller, moveNamed(driller, "seisme"), at(14, 0)) == 20);
    CHECK(damageDuring(driller, moveNamed(driller, "seisme"), at(14, 0, 0.8)) == 0);
}

TEST_CASE("Brawlers : le Foreur lancé dans un pilier reste sonné, le moteur à découvert") {
    const BrawlerSheet& sheet = sheetOf("foreur");
    Brawler boss = awake(sheet, moveNamed(sheet, "charge_elan"));
    boss.attack = &sheet.attacks[3];
    boss.lastSeen = {14, 0, 0};
    sim::ObstacleTerrain mine(kFlat, 0);
    mine.setObstacles({{11 * 256, 0, 384, 0, 8 * 256}});
    const Fighter player = at(14, 0);
    std::set<int> seen;
    for (int i = 0; i < 200; ++i) {
        thinkBrawler(boss, {&player, 1}, mine);
        seen.insert(boss.move);
    }
    CHECK(seen.contains(common_move::Open));
}

TEST_CASE("Brawlers : crever les poches de la Mère l'ouvre avant son gaz") {
    const BrawlerSheet& sheet = sheetOf("mere_des_marais");
    Brawler boss = awake(sheet, moveNamed(sheet, "poches"));
    boss.attack = &sheet.attacks[3];
    hurtBrawler(boss, 40, 0);
    CHECK(boss.move == moveNamed(sheet, "poches"));
    hurtBrawler(boss, 40, 0);
    CHECK(boss.move == common_move::OpenStart);
}

TEST_CASE("Brawlers : le dos du Décontamineur est fragile, sa combinaison non") {
    const Brawler boss = awake(sheetOf("decontamineur"), common_move::Idle);
    const data::AttackDef knife{20, data::DamageType::Slash, 200, 500, 1, std::nullopt};
    sim::PlayerState behind;
    behind.position = toUnits({-2, 0, 0});
    sim::PlayerState ahead;
    ahead.position = toUnits({2, 0, 0});
    ahead.yaw = net::quantizeYaw(180.0f);
    const auto back = strikeBrawler(boss, behind, knife, kFlat);
    const auto front = strikeBrawler(boss, ahead, knife, kFlat);
    REQUIRE((back && front));
    CHECK(back->kind == net::BossHitKind::Weak);
    CHECK(front->kind == net::BossHitKind::Armor);
    CHECK(back->damage > front->damage);
}

TEST_CASE("Brawlers : un long combat emploie toutes leurs attaques, sans sortir de l'arène") {
    for (const BrawlerSheet* sheet : brawlerSheets()) {
        CAPTURE(sheet->model);
        Brawler boss = sleepingBrawler(*sheet, {0, 0, 0}, 0.0, net::kFirstBossEntity);
        boss.disturbed = true;
        std::set<int> seen;
        const double reach = std::min(sheet->arena.halfLength, 26.0) - 3.0;
        for (int tick = 0; tick < 20 * 400; ++tick) {
            const double around = tick * 0.005;
            const double away = reach * (0.55 + 0.42 * std::sin(tick * 0.0023));
            const Fighter runner = at(sheet->arena.ahead + away * std::cos(around),
                                      std::min(away, 8.0) * std::sin(around));
            thinkBrawler(boss, {&runner, 1}, kFlat);
            (void)brawlerBlows(boss, {&runner, 1}, kFlat);
            if (tick == 20 * 200) {
                boss.health = boss.maxHealth / 4; // la fin du combat : les attaques gardées pour elle
            }
            seen.insert(boss.move);
            const Spot center = moved(boss.home, boss.homeYaw, sheet->arena.ahead);
            REQUIRE(flatDistance(center, boss.at) < sheet->arena.halfLength + 0.1);
        }
        for (const BossAttackDef& attack : sheet->attacks) {
            CAPTURE(sheet->moves[attack.move].name);
            CHECK(seen.contains(attack.move));
        }
        CHECK(seen.contains(common_move::Open));
    }
}

TEST_CASE("Arènes : on entre dans une enceinte fermée, on n'en sort pas") {
    sim::ObstacleTerrain terrain(kFlat, 0);
    const sim::Enclosure disc{0, 0, -256, 2560, 0, 10 * 256, 0};
    const sim::Enclosure box{0, 0, -256, 2560, net::quantizeYaw(30.0f), 10 * 256, 5 * 256};
    for (const sim::Enclosure& arena : {disc, box}) {
        terrain.setEnclosures({arena});
        net::InputCommand run;
        run.moveForward = net::kMaxAxisUnits;
        run.buttons = static_cast<std::uint16_t>(net::InputButton::Jump);
        for (const float heading : {0.0f, 30.0f, 100.0f, 215.0f, 300.0f}) {
            sim::PlayerState inside;
            sim::PlayerState above;
            above.position = {0, 0, 20 * 256};
            run.yaw = net::quantizeYaw(heading);
            for (int i = 0; i < 200; ++i) {
                inside = sim::step(inside, run, terrain);
                REQUIRE(arena.covers(inside.position[0], inside.position[1]));
            }
            above = sim::step(above, run, terrain);
            CHECK(terrain.enclosureAround(above.position) == nullptr); // à l'étage au-dessus
            sim::PlayerState outside;
            outside.position = {-15 * 256, 0, 0};
            run.yaw = 0;
            for (int i = 0; i < 80; ++i) {
                outside = sim::step(outside, run, terrain);
            }
            CHECK(arena.covers(outside.position[0], outside.position[1])); // on y entre
        }
    }
}

TEST_CASE("Arènes : elle se ferme quand le boss s'éveille, et se rouvre à sa mort") {
    for (const BrawlerSheet* sheet : brawlerSheets()) {
        CAPTURE(sheet->model);
        GameWorld world = worldWith(sheet->marker, 10.0); // le joueur est devant lui, à l'est
        world.setVitals(0, Vitals{});
        bool closed = false;
        for (int i = 0; i < 40; ++i) {
            world.step();
            for (const net::GameEvent& event : world.takeEvents(0)) {
                const auto* arena = std::get_if<net::ArenaState>(&event);
                closed = closed || (arena && arena->closed && arena->species == sheet->species);
            }
        }
        CHECK(world.bosses().front().closed);
        CHECK(closed);
    }
}

TEST_CASE("Brawlers : le fourgon se touche sur toute sa longueur, pas dans le vide à côté") {
    const BrawlerSheet& sheet = sheetOf("gardien_recrutement");
    Brawler truck = awake(sheet, common_move::Idle);
    const data::AttackDef knife{10, data::DamageType::Slash, 150, 500, 1, std::nullopt};
    const auto touches = [&](const Spot& feet, const Spot& aim) {
        sim::PlayerState state;
        state.position = toUnits(feet);
        state.yaw = toYawUnits(headingTo(feet, aim));
        return strikeBrawler(truck, state, knife, kFlat).has_value();
    };
    CHECK(touches({4.6, 0.0, 0.0}, {0.0, 0.0, 0.0}));   // devant le capot
    CHECK(touches({-4.6, 0.0, 0.0}, {0.0, 0.0, 0.0}));  // derrière les portes
    CHECK(touches({2.5, 2.6, 0.0}, {2.5, 0.0, 0.0}));   // contre l'aile
    CHECK_FALSE(touches({0.0, 4.6, 0.0}, {0.0, 0.0, 0.0})); // à trois mètres du flanc
}

TEST_CASE("Boss : équilibre mesuré avec un joueur qui se bat au pistolet" * doctest::skip()) {
    for (const BrawlerSheet* sheet : brawlerSheets()) {
        for (const auto& [name, damage, type, cooldown, range] :
             {std::tuple{std::string("pistolet"), std::uint16_t{30}, data::DamageType::Bullet, 10, 14.0},
              std::tuple{std::string("lance"), std::uint16_t{22}, data::DamageType::Pierce, 16, 2.0},
              std::tuple{std::string("pied-de-biche"), std::uint16_t{16}, data::DamageType::Blunt, 15, 2.0}}) {
            Brawler boss = sleepingBrawler(*sheet, {0, 0, 0}, 0.0, net::kFirstBossEntity);
            boss.disturbed = true;
            const data::AttackDef attack{damage, type, 220, 500, 1, std::nullopt};
            std::uint32_t taken = 0;
            int tick = 0;
            Spot me{sheet->shape.elbowRoom + 4.0, 0.0, 0.0};
            for (; tick < 20 * 1500 && boss.move != common_move::Death; ++tick) {
                // Il tourne autour du boss vers son point faible, et ne frappe que quand le boss se remet.
                const double side = boss.yaw + sheet->weak.yaw * kDegree;
                const double wanted = sheet->shape.elbowRoom + range * 0.5;
                const Spot goal = moved(boss.at, side, wanted);
                const double left = flatDistance(me, goal);
                me = moved(me, headingTo(me, goal), std::min(left, 4.5 / kTickRate));
                const Fighter fighter{0, {me.x, me.y, 0.0}, true, false};
                thinkBrawler(boss, {&fighter, 1}, kFlat);
                for (const Blow& blow : brawlerBlows(boss, {&fighter, 1}, kFlat)) {
                    taken += blow.damage;
                }
                if (tick % cooldown == 0 && flatDistance(me, boss.at) < wanted + 1.0) {
                    sim::PlayerState state;
                    state.position = toUnits(me);
                    state.yaw = toYawUnits(headingTo(me, boss.at));
                    data::AttackDef reach = attack;
                    reach.reachCm = static_cast<std::uint16_t>(range * 100 + 200);
                    if (const auto hit = strikeBrawler(boss, state, reach, kFlat)) {
                        hurtBrawler(boss, hit->damage, 0);
                    }
                }
            }
            MESSAGE(sheet->model, " / ", name, " : ", tick / 20, " s, ", taken, " PV perdus sans esquiver");
        }
    }
}
