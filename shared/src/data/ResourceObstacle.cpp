#include "odyssee/data/ResourceObstacle.hpp"

namespace odyssee::data {

namespace {

/// Rayon et hauteur (1/256 m) du volume de chaque forme, d'après la taille des modèles affichés
/// (godot/scripts/resource_looks.gd). Hauteur 0 : pas d'obstacle.
struct Size {
    std::int32_t radius;
    std::int32_t height;
};

Size sizeOf(ResourceShape shape) {
    switch (shape) {
    case ResourceShape::Tree:
        return {70, 1280}; // tronc, 27 cm de rayon ; 5 m
    case ResourceShape::Rock:
        return {128, 180}; // 50 cm ; 70 cm, on peut monter dessus
    case ResourceShape::Vein:
        return {154, 230};
    case ResourceShape::Crate:
        return {128, 192};
    case ResourceShape::Cabinet:
    case ResourceShape::Shelf:
        return {115, 512}; // 45 cm ; 2 m
    case ResourceShape::Bush:
    case ResourceShape::Pebble:
    case ResourceShape::Log:
        break;
    }
    return {0, 0};
}

} // namespace

std::optional<sim::Obstacle> resourceObstacle(ResourceShape shape,
                                              const std::array<std::int32_t, 3>& base) {
    const Size size = sizeOf(shape);
    if (size.height == 0) {
        return std::nullopt;
    }
    // Le bas descend un peu sous la base : pas de fente sous l'obstacle sur une pente.
    return sim::Obstacle{base[0], base[1], size.radius, base[2] - 128, base[2] + size.height};
}

} // namespace odyssee::data
