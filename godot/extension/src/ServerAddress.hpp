// Adresse d'un serveur saisie par le joueur : « 89.92.152.61 » ou « 89.92.152.61:58121 ».
#pragma once

#include "odyssee/net/Address.hpp"

#include <optional>
#include <string_view>

namespace odyssee::godot {

/// Port par défaut (kDefaultPort) si absent. std::nullopt si l'adresse ou le port est invalide.
[[nodiscard]] std::optional<net::Address> parseServerAddress(std::string_view text);

} // namespace odyssee::godot
