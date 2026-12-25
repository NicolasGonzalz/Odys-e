#include "sky/Sky.hpp"

#include "resources/SeededRandom.hpp"

#include <algorithm>
#include <array>
#include <cstdlib>

namespace odyssee::server {

namespace {

/// Une météo : ses chances d'être tirée, et combien de minutes elle dure.
struct WeatherOdds {
    net::Weather weather;
    std::uint32_t weight;
    std::uint32_t leastMinutes;
    std::uint32_t mostMinutes;
};

constexpr std::array<WeatherOdds, net::kWeatherCount> kOdds{{
    {net::Weather::Clear, 45, 6, 14},
    {net::Weather::Cloudy, 25, 4, 9},
    {net::Weather::Rain, 16, 3, 7},
    {net::Weather::Storm, 6, 3, 5},
    {net::Weather::Fog, 8, 3, 6},
}};

/// Midi et demi passé d'une heure : le moment le plus chaud. Douze heures plus tard, le plus froid.
constexpr std::int32_t kWarmestTick = 13 * static_cast<std::int32_t>(sim::kTicksPerHour);
constexpr std::int32_t kWarmestDegrees = 3;

const WeatherOdds& drawOdds(SeededRandom& dice) {
    std::uint32_t total = 0;
    for (const WeatherOdds& odds : kOdds) {
        total += odds.weight;
    }
    std::uint64_t pick = dice.below(total);
    for (const WeatherOdds& odds : kOdds) {
        if (pick < odds.weight) {
            return odds;
        }
        pick -= odds.weight;
    }
    return kOdds.front();
}

void changeWeather(Sky& sky) {
    SeededRandom dice(std::uint64_t{sky.clock.day} * sim::kTicksPerDay + sky.clock.tick);
    const WeatherOdds& odds = drawOdds(dice);
    const std::uint64_t minutes =
        odds.leastMinutes + dice.below(odds.mostMinutes - odds.leastMinutes + 1);
    sky.weather = odds.weather;
    sky.weatherTicksLeft = static_cast<std::uint32_t>(minutes * 60 * kTickRate);
}

/// Un degré perdu par heure d'écart avec le moment le plus chaud : -9 °C au cœur de la nuit.
std::int32_t hourWarmth(const sim::DayClock& clock) {
    constexpr auto kDay = static_cast<std::int32_t>(sim::kTicksPerDay);
    const std::int32_t away = std::abs(static_cast<std::int32_t>(clock.tick) - kWarmestTick);
    return kWarmestDegrees -
           std::min(away, kDay - away) / static_cast<std::int32_t>(sim::kTicksPerHour);
}

std::int32_t weatherWarmth(net::Weather weather, bool sheltered) {
    switch (weather) {
    case net::Weather::Clear:
        return 0;
    case net::Weather::Cloudy:
        return -1;
    case net::Weather::Fog:
        return -2;
    case net::Weather::Rain:
        return sheltered ? -1 : -5;
    case net::Weather::Storm:
        return sheltered ? -2 : -9;
    }
    return 0;
}

} // namespace

Sky stepSky(Sky sky) {
    sky.clock = sim::next(sky.clock);
    if (sky.weatherTicksLeft > 0) {
        --sky.weatherTicksLeft;
    }
    if (sky.weatherTicksLeft == 0) {
        changeWeather(sky);
    }
    return sky;
}

std::int32_t skyWarmth(const Sky& sky, bool sheltered) {
    return hourWarmth(sky.clock) + weatherWarmth(sky.weather, sheltered);
}

net::WorldSky toWorldSky(const Sky& sky, bool leap) {
    return {static_cast<std::uint16_t>(sky.clock.tick), static_cast<std::uint16_t>(sky.clock.day),
            sky.weather, leap};
}

} // namespace odyssee::server
