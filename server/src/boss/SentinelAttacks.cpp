#include "boss/SentinelAttacks.hpp"

#include "boss/Sight.hpp"

#include <algorithm>
#include <cmath>
#include <numbers>

namespace odyssee::server {

namespace {

constexpr double kBurstSweep = 24.0; ///< degrés, de sa droite à sa gauche
constexpr double kBurstReach = 60.0;
constexpr double kBulletWidth = 0.9;
constexpr double kMuzzleHeight = 5.0;
constexpr std::uint32_t kTicksPerBullet = 2;

constexpr double kShieldAhead = 4.0; ///< où le bouclier s'abat, devant elle
constexpr double kShieldRadius = 3.2;
constexpr double kWaveThickness = 0.35; ///< plus haut que ça au-dessus du sol, l'onde passe dessous

constexpr double kBeamSweep = 62.0;
constexpr double kBeamHalfAngle = 9.0;
constexpr double kBeamReach = 50.0;

/// Avancement (0 à 1) entre deux instants du mouvement en cours, vu par les joueurs.
double progress(double seconds, double from, double to) {
    return std::clamp((seconds - from) / (to - from), 0.0, 1.0);
}

/// Cap d'un balayage de droite à gauche (à droite : cap plus grand, y va vers le sud).
double sweepYaw(const Sentinel& boss, double degrees, double done) {
    return boss.yaw + degrees * kDegree * (1.0 - 2.0 * done);
}

double secondsShown(const Sentinel& boss) {
    return (static_cast<double>(boss.ticks) - kShownLateTicks) / kTickRate;
}

void fireBullet(const Sentinel& boss, std::span<const Fighter> fighters,
                const sim::Terrain& terrain, std::vector<Blow>& blows) {
    const double seconds = secondsShown(boss);
    if (seconds < kBurstStart || seconds > kBurstEnd || boss.ticks % kTicksPerBullet != 0) {
        return;
    }
    const double aim = sweepYaw(boss, kBurstSweep, progress(seconds, kBurstStart, kBurstEnd));
    const Spot muzzle{boss.at.x, boss.at.y, boss.at.z + kMuzzleHeight};
    for (const Fighter& fighter : fighters) {
        const double distance = flatDistance(boss.at, fighter.feet);
        const double off = turnBetween(aim, headingTo(boss.at, fighter.feet));
        const bool inLine = distance < kBurstReach && std::abs(off) < std::numbers::pi / 2.0 &&
                            std::abs(std::sin(off)) * distance < kBulletWidth;
        if (inLine && isClear(terrain, muzzle, chestOf(fighter))) {
            blows.push_back({fighter.id, kBulletDamage, aim, 0.0, 0.0});
        }
    }
}

/// Rayon de l'onde `seconds` après l'impact : elle part vite puis ralentit, comme à l'écran.
double waveRadius(double seconds) {
    const double left = 1.0 - std::clamp(seconds / kWaveSeconds, 0.0, 1.0);
    return kWaveReach * (1.0 - left * left);
}

bool touchesWave(const Fighter& fighter, const Spot& center) {
    const double above = fighter.feet.z - center.z;
    return (fighter.grounded || above < kWaveThickness) && std::abs(above) < 2.0;
}

void slam(Sentinel& boss, std::span<const Fighter> fighters, std::vector<Blow>& blows) {
    const double since = secondsShown(boss) - kSlamImpact;
    if (since < 0.0 || since > kWaveSeconds + 1.0 / kTickRate) {
        return;
    }
    const bool impact = since < 1.0 / kTickRate;
    if (impact) {
        boss.waveCenter = moved(boss.at, boss.yaw, kShieldAhead);
    }
    const double inner = waveRadius(since - 1.0 / kTickRate) - 0.5; // un joueur a une épaisseur
    const double outer = waveRadius(since);
    for (const Fighter& fighter : fighters) {
        const double distance = flatDistance(boss.waveCenter, fighter.feet);
        const double away = headingTo(boss.waveCenter, fighter.feet);
        if (impact && distance < kShieldRadius && boss.marks(fighter.id)) {
            blows.push_back({fighter.id, kSlamDamage, away, 7.0, 4.0});
        } else if (distance >= inner && distance <= outer && touchesWave(fighter, boss.waveCenter) &&
                   boss.marks(fighter.id)) {
            blows.push_back({fighter.id, kWaveDamage, away, 5.0, 3.5});
        }
    }
}

/// Le bouclier en avant : tout ce qui est juste devant, sur sa largeur, est percuté.
void ram(Sentinel& boss, std::span<const Fighter> fighters, std::vector<Blow>& blows) {
    for (const Fighter& fighter : fighters) {
        const double distance = flatDistance(boss.at, fighter.feet);
        const double off = turnBetween(boss.yaw, headingTo(boss.at, fighter.feet));
        const double ahead = std::cos(off) * distance;
        const double aside = std::sin(off) * distance;
        const bool inFront = ahead > -0.5 && ahead < 2.8 && std::abs(aside) < 2.2 &&
                             std::abs(fighter.feet.z - boss.at.z) < 3.0;
        if (inFront && boss.marks(fighter.id)) {
            const double side = aside < 0.0 ? -35.0 : 35.0; // rejeté du côté où il était
            blows.push_back({fighter.id, kChargeDamage, boss.yaw + side * kDegree, 10.0, 4.5});
        }
    }
}

} // namespace

std::vector<Blow> sentinelBlows(Sentinel& boss, std::span<const Fighter> fighters,
                                const sim::Terrain& terrain) {
    std::vector<Blow> blows;
    if (boss.move == SentinelMove::Burst) {
        fireBullet(boss, fighters, terrain, blows);
    } else if (boss.move == SentinelMove::Slam) {
        slam(boss, fighters, blows);
    } else if (boss.move == SentinelMove::Charge) {
        ram(boss, fighters, blows);
    }
    return blows;
}

bool isInBeam(const Sentinel& boss, const Fighter& fighter, const sim::Terrain& terrain) {
    const double seconds = secondsShown(boss);
    if (boss.move != SentinelMove::Search || seconds < kSearchStart || seconds > kSearchEnd) {
        return false;
    }
    const double done = progress(seconds, kSearchStart, kSearchEnd);
    const double eased = done * done * (3.0 - 2.0 * done); // la tête part et s'arrête en douceur
    const double beam = sweepYaw(boss, kBeamSweep, eased);
    const double off = turnBetween(beam, headingTo(boss.at, fighter.feet));
    return std::abs(off) < kBeamHalfAngle * kDegree &&
           flatDistance(boss.at, fighter.feet) < kBeamReach && canSee(boss, fighter, terrain);
}

} // namespace odyssee::server
