#include "ServerAddress.hpp"

#include "odyssee/core/Config.hpp"

#include <charconv>
#include <cstdint>

namespace odyssee::godot {

namespace {

std::string_view trimmed(std::string_view text) {
    const auto first = text.find_first_not_of(" \t");
    if (first == std::string_view::npos) {
        return {};
    }
    const auto last = text.find_last_not_of(" \t");
    return text.substr(first, last - first + 1);
}

std::optional<std::uint16_t> parsePort(std::string_view text) {
    std::uint32_t port = 0;
    const auto [end, error] = std::from_chars(text.data(), text.data() + text.size(), port);
    if (error != std::errc{} || end != text.data() + text.size() || port == 0 || port > 65535) {
        return std::nullopt;
    }
    return static_cast<std::uint16_t>(port);
}

} // namespace

std::optional<net::Address> parseServerAddress(std::string_view text) {
    const std::string_view address = trimmed(text);
    const auto colon = address.find(':');
    if (colon == std::string_view::npos) {
        return net::Address::parse(address, kDefaultPort);
    }
    const auto port = parsePort(address.substr(colon + 1));
    if (!port) {
        return std::nullopt;
    }
    return net::Address::parse(address.substr(0, colon), *port);
}

} // namespace odyssee::godot
