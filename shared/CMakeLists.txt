# Code partagé client/serveur : protocole, sérialisation, simulation déterministe.
add_library(odyssee_shared STATIC
    src/ByteBuffer.cpp
    src/Log.cpp
    src/client/InputHistory.cpp
    src/client/Interpolation.cpp
    src/client/Prediction.cpp
    src/client/SnapshotObstacles.cpp
    src/client/ServerLink.cpp
    src/client/TrafficMeter.cpp
    src/data/AttackDef.cpp
    src/data/AttackReader.cpp
    src/data/Catalog.cpp
    src/data/CreatureCatalog.cpp
    src/data/CreatureReader.cpp
    src/data/DataText.cpp
    src/data/DataValues.cpp
    src/data/ItemDef.cpp
    src/data/ItemReader.cpp
    src/data/RecipeDef.cpp
    src/data/RecipeReader.cpp
    src/data/ResourceCatalog.cpp
    src/data/ResourceDef.cpp
    src/data/ResourceObstacle.cpp
    src/data/ResourceReader.cpp
    src/data/StationKind.cpp
    src/data/StationPlacement.cpp
    src/data/StoryCatalog.cpp
    src/data/StoryReader.cpp
    src/data/TextFile.cpp
    src/net/Acknowledgements.cpp
    src/net/Address.cpp
    src/net/ClientConnection.cpp
    src/net/ControlMessages.cpp
    src/net/GameMessages.cpp
    src/net/GamePacket.cpp
    src/net/NetworkSimulator.cpp
    src/net/PacketFraming.cpp
    src/net/PlayerName.cpp
    src/net/Quantize.cpp
    src/net/InviteCode.cpp
    src/net/PacketHeader.cpp
    src/net/ReceivedPackets.cpp
    src/net/ReliableCodec.cpp
    src/net/GameEvents.cpp
    src/net/ReliableReceiver.cpp
    src/net/ReliableSender.cpp
    src/net/Session.cpp
    src/quest/Barriers.cpp
    src/quest/Mechanism.cpp
    src/quest/Milestone.cpp
    src/sim/Barrier.cpp
    src/sim/Enclosure.cpp
    src/sim/FixedMath.cpp
    src/sim/Movement.cpp
    src/sim/ObstacleTerrain.cpp
    src/sim/ProvisionalGround.cpp
    src/sim/Replication.cpp
    src/sim/Water.cpp
    src/world/BoxGrid.cpp
    src/world/Climate.cpp
    src/world/CollisionShape.cpp
    src/world/HeightField.cpp
    src/world/WorldFileReader.cpp
    src/world/WorldFileLoader.cpp
    src/world/WorldFileWriter.cpp
    src/world/WorldFingerprint.cpp
    src/world/WorldTerrain.cpp
)
add_library(odyssee::shared ALIAS odyssee_shared)

# Socket UDP : une implémentation par plateforme.
if(WIN32)
    target_sources(odyssee_shared PRIVATE
        src/net/win32/UdpSocketWin32.cpp
        src/net/win32/WinsockRuntime.cpp
    )
    target_link_libraries(odyssee_shared PRIVATE ws2_32) # bibliothèque Winsock
else()
    target_sources(odyssee_shared PRIVATE src/net/posix/UdpSocketPosix.cpp)
endif()

target_include_directories(odyssee_shared PUBLIC ${CMAKE_CURRENT_SOURCE_DIR}/include)
target_compile_definitions(odyssee_shared PUBLIC
    ODYSSEE_VERSION_STRING="${PROJECT_VERSION}")
odyssee_set_options(odyssee_shared)

# L'extension Godot est une bibliothèque dynamique : shared/ y est lié, il doit être relogeable.
if(ODYSSEE_BUILD_GODOT)
    set_target_properties(odyssee_shared PROPERTIES POSITION_INDEPENDENT_CODE ON)
endif()

# shared/ reste compilable sans exceptions ni RTTI (ancienne contrainte Unreal, ADR 0003) : on le vérifie ici.
if(MSVC)
    target_compile_options(odyssee_shared PRIVATE /GR-)
endif()
