#pragma once

#include <cstdint>

namespace odyssee::server {

/// Générateur pseudo-aléatoire SplitMix64 : entiers seulement, même suite sur tous les
/// compilateurs (std::uniform_int_distribution, lui, varie d'une bibliothèque à l'autre).
class SeededRandom {
  public:
    explicit SeededRandom(std::uint64_t seed) : _state(seed) {}

    std::uint64_t next() {
        _state += 0x9E3779B97F4A7C15ULL;
        std::uint64_t z = _state;
        z = (z ^ (z >> 30)) * 0xBF58476D1CE4E5B9ULL;
        z = (z ^ (z >> 27)) * 0x94D049BB133111EBULL;
        return z ^ (z >> 31);
    }

    /// Entier de [0, bound[ (bound > 0).
    std::uint64_t below(std::uint64_t bound) { return next() % bound; }

    /// Entier de [-half, half].
    std::int32_t centered(std::int32_t half) {
        const auto span = static_cast<std::uint64_t>(half) * 2 + 1;
        return static_cast<std::int32_t>(static_cast<std::int64_t>(below(span)) - half);
    }

  private:
    std::uint64_t _state;
};

} // namespace odyssee::server
