// Point d'entrée de l'extension : Godot appelle odyssee_library_init au chargement, puis on
// enregistre nos classes pour qu'elles soient visibles depuis GDScript et l'éditeur.
#include "OdysseeCatalog.hpp"
#include "OdysseeConnection.hpp"
#include "OdysseeMotion.hpp"
#include "OdysseeSession.hpp"
#include "OdysseeShared.hpp"
#include "OdysseeWorld.hpp"

#include <gdextension_interface.h>
#include <godot_cpp/core/class_db.hpp>
#include <godot_cpp/core/defs.hpp>
#include <godot_cpp/godot.hpp>

namespace {

void initializeModule(godot::ModuleInitializationLevel level) {
    if (level != godot::MODULE_INITIALIZATION_LEVEL_SCENE) {
        return;
    }
    GDREGISTER_CLASS(odyssee::godot::OdysseeShared);
    GDREGISTER_CLASS(odyssee::godot::OdysseeWorld);
    GDREGISTER_CLASS(odyssee::godot::OdysseeCatalog);
    GDREGISTER_CLASS(odyssee::godot::OdysseeConnection);
    GDREGISTER_CLASS(odyssee::godot::OdysseeMotion);
    GDREGISTER_CLASS(odyssee::godot::OdysseeSession);
}

void uninitializeModule(godot::ModuleInitializationLevel /*level*/) {}

} // namespace

extern "C" {

GDExtensionBool GDE_EXPORT odyssee_library_init(GDExtensionInterfaceGetProcAddress getProcAddress,
                                                GDExtensionClassLibraryPtr library,
                                                GDExtensionInitialization* initialization) {
    godot::GDExtensionBinding::InitObject init(getProcAddress, library, initialization);
    init.register_initializer(initializeModule);
    init.register_terminator(uninitializeModule);
    init.set_minimum_library_initialization_level(godot::MODULE_INITIALIZATION_LEVEL_SCENE);
    return init.init();
}

} // extern "C"
