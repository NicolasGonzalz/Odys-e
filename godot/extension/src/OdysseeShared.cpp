#include "OdysseeShared.hpp"

#include "odyssee/core/Config.hpp"

#include <godot_cpp/core/class_db.hpp>

namespace odyssee::godot {

using ::godot::ClassDB;
using ::godot::D_METHOD;

::godot::String OdysseeShared::version() {
    return ::godot::String(ODYSSEE_VERSION_STRING);
}

int OdysseeShared::protocol_version() {
    return kProtocolVersion;
}

int OdysseeShared::tick_rate() {
    return static_cast<int>(kTickRate);
}

int OdysseeShared::default_port() {
    return kDefaultPort;
}

void OdysseeShared::_bind_methods() {
    ClassDB::bind_static_method("OdysseeShared", D_METHOD("version"), &OdysseeShared::version);
    ClassDB::bind_static_method("OdysseeShared", D_METHOD("protocol_version"),
                                &OdysseeShared::protocol_version);
    ClassDB::bind_static_method("OdysseeShared", D_METHOD("tick_rate"), &OdysseeShared::tick_rate);
    ClassDB::bind_static_method("OdysseeShared", D_METHOD("default_port"),
                                &OdysseeShared::default_port);
}

} // namespace odyssee::godot
