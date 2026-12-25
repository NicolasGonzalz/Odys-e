#include "boss/BossLair.hpp"

#include "boss/BrawlerBlows.hpp"
#include "boss/BrawlerBrain.hpp"
#include "boss/SentinelAttacks.hpp"
#include "boss/SentinelBrain.hpp"

#include <algorithm>
#include <cmath>

namespace odyssee::server {

namespace {

constexpr std::string_view kSentinelMarker = "sentinelle_portes";
constexpr std::uint8_t kSentinelSpecies = 0;
constexpr ArenaDef kSentinelArena{.ahead = 0.0, .halfLength = 50.0}; ///< au ras du mur de blizzard

/// En attendant la Clé de Porte.
constexpr std::array<SpoilDef, 3> kSentinelSpoils{{{"ingot", 12}, {"gun_part", 4}, {"battery", 2}}};

const Sentinel* sentinelIn(const BossLair& lair) {
    return std::get_if<Sentinel>(&lair.boss);
}

const Brawler& brawlerIn(const BossLair& lair) {
    return *std::get_if<Brawler>(&lair.boss);
}

std::int32_t units(double meters) {
    return static_cast<std::int32_t>(std::lround(meters * net::kPositionUnitsPerMeter));
}

} // namespace

std::optional<BossLair> lairOf(std::string_view marker, const Spot& home, double yaw,
                               net::EntityId id) {
    BossLair lair;
    if (marker == kSentinelMarker) {
        lair.boss = sleepingSentinel(home, yaw, id);
        return lair;
    }
    const BrawlerSheet* sheet = brawlerSheetOf(marker);
    if (sheet == nullptr) {
        return std::nullopt;
    }
    lair.boss = sleepingBrawler(*sheet, home, yaw, id);
    return lair;
}

Boss& bodyOf(BossLair& lair) {
    return std::visit([](auto& boss) -> Boss& { return boss; }, lair.boss);
}

const Boss& bodyOf(const BossLair& lair) {
    return std::visit([](const auto& boss) -> const Boss& { return boss; }, lair.boss);
}

std::uint8_t speciesOf(const BossLair& lair) {
    return sentinelIn(lair) ? kSentinelSpecies : brawlerIn(lair).sheet->species;
}

std::uint8_t moveOf(const BossLair& lair) {
    return std::visit([](const auto& boss) { return static_cast<std::uint8_t>(boss.move); }, lair.boss);
}

bool isAsleep(const BossLair& lair) {
    const Sentinel* sentinel = sentinelIn(lair);
    return sentinel ? sentinel->move == SentinelMove::Asleep
                    : brawlerIn(lair).move == common_move::Asleep;
}

bool isDead(const BossLair& lair) {
    const Sentinel* sentinel = sentinelIn(lair);
    return sentinel ? sentinel->move == SentinelMove::Death
                    : brawlerIn(lair).move == common_move::Death;
}

std::string_view markerOf(const BossLair& lair) {
    return sentinelIn(lair) ? kSentinelMarker : brawlerIn(lair).sheet->marker;
}

std::span<const SpoilDef> spoilsOf(const BossLair& lair) {
    return sentinelIn(lair) ? std::span<const SpoilDef>(kSentinelSpoils)
                            : brawlerIn(lair).sheet->spoils;
}

bool isDropping(const BossLair& lair) {
    const std::uint32_t agony = sentinelIn(lair)
                                    ? lengthOf(SentinelMove::Death)
                                    : brawlerIn(lair).sheet->ticksOf(common_move::Death);
    return isDead(lair) && bodyOf(lair).ticks == agony;
}

void think(BossLair& lair, std::span<const Fighter> fighters, const sim::Terrain& terrain) {
    if (auto* sentinel = std::get_if<Sentinel>(&lair.boss)) {
        return thinkSentinel(*sentinel, fighters, terrain);
    }
    thinkBrawler(*std::get_if<Brawler>(&lair.boss), fighters, terrain);
}

std::vector<Blow> blowsOf(BossLair& lair, std::span<const Fighter> fighters,
                          const sim::Terrain& terrain) {
    if (auto* sentinel = std::get_if<Sentinel>(&lair.boss)) {
        return sentinelBlows(*sentinel, fighters, terrain);
    }
    return brawlerBlows(*std::get_if<Brawler>(&lair.boss), fighters, terrain);
}

std::optional<BossStrike> strike(const BossLair& lair, const sim::PlayerState& player,
                                 const data::AttackDef& attack, const sim::Terrain& terrain) {
    if (lair.closed && !enclosureOf(lair).holds(player.position)) {
        return std::nullopt; // on ne l'abat pas de dehors, à l'abri
    }
    const Sentinel* sentinel = sentinelIn(lair);
    return sentinel ? strikeSentinel(*sentinel, player, attack, terrain)
                    : strikeBrawler(brawlerIn(lair), player, attack, terrain);
}

void hurt(BossLair& lair, std::int32_t damage, net::PlayerId player) {
    if (auto* sentinel = std::get_if<Sentinel>(&lair.boss)) {
        return hurtSentinel(*sentinel, damage, player);
    }
    hurtBrawler(*std::get_if<Brawler>(&lair.boss), damage, player);
}

void sleepAgain(BossLair& lair) {
    const Boss& boss = bodyOf(lair);
    if (auto fresh = lairOf(markerOf(lair), boss.home, boss.homeYaw, boss.id)) {
        lair.boss = fresh->boss;
    }
}

sim::Enclosure enclosureOf(const BossLair& lair) {
    const Boss& boss = bodyOf(lair);
    const ArenaDef& arena = sentinelIn(lair) ? kSentinelArena : brawlerIn(lair).sheet->arena;
    const auto center = toUnits(moved(boss.home, boss.homeYaw, arena.ahead));
    return {center[0],
            center[1],
            center[2] - units(arena.below),
            center[2] + units(arena.above),
            toYawUnits(boss.homeYaw),
            units(arena.halfLength),
            units(arena.halfWidth)};
}

void closeOrOpen(BossLair& lair, std::span<const Fighter> fighters) {
    const sim::Enclosure arena = enclosureOf(lair);
    const bool fighting = !isAsleep(lair) && !isDead(lair);
    lair.closed = fighting && std::ranges::any_of(fighters, [&](const Fighter& fighter) {
        return arena.holds(toUnits(fighter.feet));
    });
}

void appendBoss(const BossLair& lair, const std::array<std::int32_t, 3>& around,
                std::vector<net::EntityState>& entities) {
    const Boss& boss = bodyOf(lair);
    const bool gone = isDead(lair) && boss.ticks > kCarcassTicks;
    if (gone || entities.size() >= kMaxSnapshotEntities ||
        flatDistance(toSpot(around), boss.at) > kBossSightRadius) {
        return;
    }
    const auto flags =
        static_cast<std::uint8_t>((speciesOf(lair) << net::kBossSpeciesShift) | moveOf(lair));
    entities.push_back(
        {boss.id, net::EntityKind::Boss, toUnits(boss.at), toYawUnits(boss.yaw), flags});
}

} // namespace odyssee::server
