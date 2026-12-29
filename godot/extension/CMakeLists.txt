# Extension GDExtension du client Godot (ADR 0005) : le pont entre Godot et shared/ (réseau,
# prédiction, carte, catalogue). La présentation est en GDScript, dans godot/scripts.
add_library(odyssee_godot SHARED
    src/RegisterTypes.cpp
    src/CatalogDescriptions.cpp
    src/ExploredMap.cpp
    src/Journal.cpp
    src/OdysseeCatalog.cpp
    src/OdysseeConnection.cpp
    src/OdysseeMotion.cpp
    src/OdysseeSession.cpp
    src/OdysseeShared.cpp
    src/OdysseeWorld.cpp
    src/QuestView.cpp
    src/ServerAddress.cpp
    src/TerrainMesh.cpp
    src/Units.cpp
)

target_link_libraries(odyssee_godot PRIVATE odyssee::shared godot::cpp)
odyssee_set_options(odyssee_godot)

# Les en-têtes de godot-cpp ne passent pas nos avertissements stricts : inclus comme « système ».
get_target_property(GODOT_CPP_INCLUDES godot-cpp INTERFACE_INCLUDE_DIRECTORIES)
target_include_directories(odyssee_godot SYSTEM PRIVATE ${GODOT_CPP_INCLUDES})

# Nom attendu par godot/odyssee.gdextension : libodyssee.linux.template_debug.x86_64.so, etc.
get_target_property(GODOT_CPP_SUFFIX godot-cpp GODOTCPP_SUFFIX)
set_target_properties(odyssee_godot PROPERTIES
    PREFIX "lib"
    OUTPUT_NAME "odyssee${GODOT_CPP_SUFFIX}"
    CXX_VISIBILITY_PRESET hidden
    # « $<1:…> » : pas de sous-dossier Debug/Release avec Visual Studio, Godot cherche ici.
    LIBRARY_OUTPUT_DIRECTORY "$<1:${CMAKE_CURRENT_SOURCE_DIR}/../bin>"
    RUNTIME_OUTPUT_DIRECTORY "$<1:${CMAKE_CURRENT_SOURCE_DIR}/../bin>")
