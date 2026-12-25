#include "odyssee/sim/Movement.hpp"

#include "odyssee/net/Quantize.hpp"
#include "odyssee/sim/FixedMath.hpp"

#include <algorithm>
#include <array>
#include <cstddef>
#include <cstdint>
#include <cstdlib>
#include <limits>

namespace odyssee::sim {

namespace {

struct Vec2 {
    std::int32_t x = 0;
    std::int32_t y = 0;
};

std::int32_t length(std::int64_t x, std::int64_t y) {
    return static_cast<std::int32_t>(isqrt(static_cast<std::uint64_t>(x * x + y * y)));
}

std::int16_t toInt16(std::int32_t value) {
    constexpr std::int32_t low = std::numeric_limits<std::int16_t>::min();
    constexpr std::int32_t high = std::numeric_limits<std::int16_t>::max();
    return static_cast<std::int16_t>(std::clamp(value, low, high));
}

/// Position après un déplacement, ramenée dans les bornes du monde (calcul sur 64 bits : la
/// somme elle-même ne peut pas déborder).
std::int32_t advance(std::int32_t position, std::int32_t delta) {
    const std::int64_t moved = std::int64_t{position} + delta;
    return static_cast<std::int32_t>(
        std::clamp(moved, -std::int64_t{kMaxCoordinate}, std::int64_t{kMaxCoordinate}));
}

/// Direction voulue, en Q15 (longueur 1 au plus) : avancer selon le cap, pas de côté à droite.
/// Avant = (cos, sin) du cap ; droite = (-sin, cos) (x est, y sud).
/// En diagonale, la longueur est ramenée à 1 : on ne va pas plus vite en crabe.
Vec2 wishDirection(const net::InputCommand& input) {
    const std::int64_t c = cosQ15(input.yaw);
    const std::int64_t s = sinQ15(input.yaw);
    const std::int64_t forward = input.moveForward;
    const std::int64_t right = input.moveRight;
    const std::int64_t x = forward * c - right * s; // unités : Q15 × 127
    const std::int64_t y = forward * s + right * c;

    const std::int64_t norm = length(x, y);
    if (norm == 0) {
        return {};
    }
    const std::int64_t divisor = std::max(norm, std::int64_t{net::kMaxAxisUnits} * kQ15One);
    return {static_cast<std::int32_t>(x * kQ15One / divisor),
            static_cast<std::int32_t>(y * kQ15One / divisor)};
}

std::int32_t targetSpeed(bool crouched, bool sprinting, const MovementTuning& tuning) {
    if (crouched) {
        return tuning.crouchSpeed;
    }
    return sprinting ? tuning.sprintSpeed : tuning.walkSpeed;
}

/// Rapproche la vitesse horizontale de la vitesse voulue, d'au plus `accel` par tick.
void accelerate(PlayerState& state, Vec2 wish, std::int32_t speed, std::int32_t accel) {
    const std::int32_t targetX = wish.x * speed / kQ15One;
    const std::int32_t targetY = wish.y * speed / kQ15One;
    const std::int32_t dx = targetX - state.velocity[0];
    const std::int32_t dy = targetY - state.velocity[1];
    const std::int32_t gap = length(dx, dy);
    if (gap <= accel) {
        state.velocity[0] = toInt16(targetX);
        state.velocity[1] = toInt16(targetY);
        return;
    }
    state.velocity[0] = toInt16(state.velocity[0] + dx * accel / gap);
    state.velocity[1] = toInt16(state.velocity[1] + dy * accel / gap);
}

/// Saute si on est au sol, qu'on le demande et qu'il reste assez d'endurance.
bool tryJump(PlayerState& state, const net::InputCommand& input, bool grounded,
             const MovementTuning& tuning) {
    if (!grounded || !input.isPressed(net::InputButton::Jump) || state.stamina < tuning.jumpCost) {
        return false;
    }
    state.velocity[2] = toInt16(tuning.jumpSpeed);
    state.stamina = static_cast<std::uint16_t>(state.stamina - tuning.jumpCost);
    return true;
}

void applyGravity(PlayerState& state, bool onGround, const MovementTuning& tuning) {
    if (onGround) {
        state.velocity[2] = 0;
        return;
    }
    state.velocity[2] = toInt16(std::max(state.velocity[2] - tuning.gravity, -tuning.maxFallSpeed));
}

/// Hauteur (sur 64 bits, pour ne pas déborder) à laquelle on cherche un sol : z + `reach`.
std::int32_t reachUp(std::int32_t z, std::int64_t reach) {
    return static_cast<std::int32_t>(
        std::min<std::int64_t>(std::int64_t{z} + reach, kMaxCoordinate));
}

void stopHorizontally(PlayerState& state) {
    state.velocity[0] = 0;
    state.velocity[1] = 0;
}

/// Vrai si le joueur ne peut pas aller en (x, y) en parcourant `distance` : un volume solide entre
/// les genoux (au-dessus d'une petite marche) et la tête, ou aucun sol à portée de pieds (le relief
/// passe au-dessus : y aller, ce serait entrer dans la colline et tomber sous la carte), au sol
/// comme en l'air ; au sol, une pente de plus de 45° (montée plus grande que la distance, au-delà
/// d'une petite marche).
bool isBlocked(const PlayerState& state, std::int32_t x, std::int32_t y, std::int64_t distance,
               const Terrain& terrain, bool grounded, const MovementTuning& tuning) {
    const std::int32_t z = state.position[2];
    if (terrain.isSolid(x, y, reachUp(z, tuning.stepHeight), reachUp(z, tuning.height))) {
        return true;
    }
    const std::int64_t climb = distance + tuning.stepHeight;
    const std::int32_t ground = terrain.groundBelow(x, y, reachUp(z, climb));
    if (ground == kNoGround) {
        return true;
    }
    return grounded && std::int64_t{ground} - z > climb;
}

/// Glisse le long d'un obstacle : garde le seul axe (x ou y) qui passe, le plus rapide d'abord,
/// et annule la vitesse sur l'autre. Renvoie faux si aucun des deux ne passe.
bool slide(PlayerState& state, const Terrain& terrain, bool grounded,
           const MovementTuning& tuning) {
    const bool xFirst = std::abs(state.velocity[0]) >= std::abs(state.velocity[1]);
    for (const int axis : {xFirst ? 0 : 1, xFirst ? 1 : 0}) {
        const std::int32_t speed = state.velocity[static_cast<std::size_t>(axis)];
        if (speed == 0) {
            continue;
        }
        std::array<std::int32_t, 2> to{state.position[0], state.position[1]};
        to[static_cast<std::size_t>(axis)] = advance(to[static_cast<std::size_t>(axis)], speed);
        if (!isBlocked(state, to[0], to[1], std::abs(speed), terrain, grounded, tuning)) {
            state.position[0] = to[0];
            state.position[1] = to[1];
            state.velocity[static_cast<std::size_t>(1 - axis)] = 0;
            return true;
        }
    }
    return false;
}

/// Déplacement horizontal : tout droit si rien ne gêne, sinon en glissant le long de l'obstacle
/// (mur, tronc, pente trop raide), sinon arrêt.
void moveHorizontally(PlayerState& state, const Terrain& terrain, bool grounded,
                      const MovementTuning& tuning) {
    const std::int32_t x = advance(state.position[0], state.velocity[0]);
    const std::int32_t y = advance(state.position[1], state.velocity[1]);
    const std::int64_t distance = length(state.velocity[0], state.velocity[1]);
    if (!isBlocked(state, x, y, distance, terrain, grounded, tuning)) {
        state.position[0] = x;
        state.position[1] = y;
        return;
    }
    if (!slide(state, terrain, grounded, tuning)) {
        stopHorizontally(state);
    }
}

/// En montant (saut), la tête bute sur un plafond : le joueur reste sous le plafond et retombe.
void hitCeiling(PlayerState& state, const Terrain& terrain, std::int32_t before,
                const MovementTuning& tuning) {
    if (state.velocity[2] <= 0) {
        return;
    }
    if (terrain.isSolid(state.position[0], state.position[1], reachUp(before, tuning.height),
                        reachUp(state.position[2], tuning.height))) {
        state.position[2] = before;
        state.velocity[2] = 0;
    }
}

/// Déplacement vertical et contact avec le sol. En descente, un joueur qui était au sol y reste
/// collé (pas de petits sauts à chaque tick sur une pente). `distance` : ce qu'il vient de parcourir
/// à l'horizontale, donc ce qu'il a pu monter (isBlocked). Renvoie vrai s'il est au sol.
bool moveVertically(PlayerState& state, const Terrain& terrain, bool stickToGround,
                    std::int64_t distance, const MovementTuning& tuning) {
    const std::int32_t before = state.position[2];
    state.position[2] = advance(before, state.velocity[2]);
    hitCeiling(state, terrain, before, tuning);
    // Le sol cherché part d'au-dessus des pieds d'avant (d'une marche) : on ne traverse pas un
    // plancher en tombant vite, et on monte sur une marche franchie à l'horizontale.
    const std::int32_t ground = terrain.groundBelow(state.position[0], state.position[1],
                                                    reachUp(before, distance + tuning.stepHeight));
    const bool landed = state.position[2] <= ground;
    const bool snapped = stickToGround && state.velocity[2] <= 0 &&
                         std::int64_t{state.position[2]} - ground <= tuning.snapDown;
    if (landed || snapped) {
        state.position[2] = ground;
        state.velocity[2] = 0;
        return true;
    }
    return false;
}

void updateStamina(PlayerState& state, bool sprinted, bool moving, const MovementTuning& tuning) {
    std::int32_t stamina = state.stamina;
    if (sprinted) {
        stamina -= std::min(tuning.sprintCost, stamina);
    } else {
        stamina += moving ? tuning.regenMoving : tuning.regenStill;
    }
    state.stamina = static_cast<std::uint16_t>(std::clamp(stamina, 0, tuning.maxStamina));
}

/// Vidée en courant, l'endurance doit remonter jusqu'à `exhaustedUntil` avant de pouvoir recourir :
/// sinon on alternerait course et marche à chaque tick, endurance à zéro.
bool isExhausted(const PlayerState& before, const PlayerState& after,
                 const MovementTuning& tuning) {
    if (after.stamina == 0) {
        return true;
    }
    return before.has(kExhausted) && after.stamina < tuning.exhaustedUntil;
}

std::uint8_t flagsOf(bool grounded, bool crouched, bool sprinting, bool exhausted) {
    unsigned flags = 0;
    flags |= grounded ? unsigned{kGrounded} : 0U;
    flags |= crouched ? unsigned{kCrouched} : 0U;
    flags |= sprinting ? unsigned{kSprinting} : 0U;
    flags |= exhausted ? unsigned{kExhausted} : 0U;
    return static_cast<std::uint8_t>(flags);
}

/// Le monde vu de l'intérieur d'une arène fermée : tout ce qui est dehors est un mur.
class EnclosedTerrain final : public Terrain {
  public:
    EnclosedTerrain(const Terrain& world, const Enclosure& enclosure)
        : _world(&world), _enclosure(&enclosure) {}

    [[nodiscard]] std::int32_t groundHeight(std::int32_t x, std::int32_t y) const override {
        return _world->groundHeight(x, y);
    }
    [[nodiscard]] std::int32_t groundBelow(std::int32_t x, std::int32_t y,
                                           std::int32_t z) const override {
        return _world->groundBelow(x, y, z);
    }
    [[nodiscard]] bool isSolid(std::int32_t x, std::int32_t y, std::int32_t bottom,
                               std::int32_t top) const override {
        return !_enclosure->covers(x, y) || _world->isSolid(x, y, bottom, top);
    }

  private:
    const Terrain* _world;
    const Enclosure* _enclosure;
};

PlayerState stepOn(const PlayerState& state, const net::InputCommand& input, const Terrain& terrain,
                   const MovementTuning& tuning) {
    PlayerState next = state;
    next.yaw = input.yaw;
    next.pitch = input.pitch;

    const bool grounded = state.has(kGrounded);
    const bool crouched = input.isPressed(net::InputButton::Crouch);
    const Vec2 wish = wishDirection(input);
    const bool moving = wish.x != 0 || wish.y != 0;
    const bool sprinting = input.isPressed(net::InputButton::Sprint) && !crouched && moving &&
                           !state.has(kExhausted) && state.stamina > 0;

    accelerate(next, wish, targetSpeed(crouched, sprinting, tuning),
               grounded ? tuning.groundAccel : tuning.airAccel);
    const bool jumped = tryJump(next, input, grounded, tuning);
    applyGravity(next, grounded && !jumped, tuning);
    moveHorizontally(next, terrain, grounded && !jumped, tuning);
    const std::int64_t distance = length(next.velocity[0], next.velocity[1]);
    const bool nowGrounded = moveVertically(next, terrain, grounded && !jumped, distance, tuning);

    if (!jumped) {
        updateStamina(next, sprinting && grounded, moving, tuning);
    }
    next.flags = flagsOf(nowGrounded, crouched, sprinting, isExhausted(state, next, tuning));
    return next;
}

} // namespace

PlayerState step(const PlayerState& state, const net::InputCommand& input, const Terrain& terrain,
                 const MovementTuning& tuning) {
    if (const Enclosure* enclosure = terrain.enclosureAround(state.position)) {
        return stepOn(state, input, EnclosedTerrain(terrain, *enclosure), tuning);
    }
    return stepOn(state, input, terrain, tuning);
}

} // namespace odyssee::sim
