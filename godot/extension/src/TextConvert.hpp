// Textes et noms entre shared/ (UTF-8, std::string) et Godot (String, StringName).
#pragma once

#include <godot_cpp/variant/string.hpp>

#include <string>
#include <string_view>

namespace odyssee::godot {

[[nodiscard]] inline ::godot::String toGodot(std::string_view text) {
    return ::godot::String::utf8(text.data(), static_cast<int64_t>(text.size()));
}

[[nodiscard]] inline std::string toUtf8(const ::godot::String& text) {
    return text.utf8().get_data();
}

} // namespace odyssee::godot
