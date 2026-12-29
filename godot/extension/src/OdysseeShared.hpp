// Constantes de shared/ (version, protocole, cadence) lisibles depuis GDScript.
#pragma once

#include <godot_cpp/classes/object.hpp>
#include <godot_cpp/variant/string.hpp>

namespace odyssee::godot {

/// Fonctions statiques seulement : `OdysseeShared.protocol_version()` en GDScript.
class OdysseeShared : public ::godot::Object {
    GDCLASS(OdysseeShared, ::godot::Object)

  public:
    static ::godot::String version();
    static int protocol_version();
    static int tick_rate();
    static int default_port();

  protected:
    static void _bind_methods();
};

} // namespace odyssee::godot
