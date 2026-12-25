# Cœur du serveur, en bibliothèque pour pouvoir le tester.
add_library(odyssee_server_core STATIC
    src/Server.cpp
    src/CatalogLoading.cpp
    src/CreatureLoading.cpp
    src/ChallengeTokens.cpp
    src/ClientRegistry.cpp
    src/CommandLine.cpp
    src/ecs/EntityPool.cpp
    src/ConnectionService.cpp
    src/Crafting.cpp
    src/GameStep.cpp
    src/GameWorld.cpp
    src/GameWorldBoss.cpp
    src/GameWorldFauna.cpp
    src/GameWorldFight.cpp
    src/GameWorldSave.cpp
    src/GameWorldLooks.cpp
    src/GameWorldStory.cpp
    src/GameWorldMap.cpp
    src/GameWorldStations.cpp
    src/GameWorldSky.cpp
    src/GameWorldNotes.cpp
    src/GameWorldQuest.cpp
    src/StoryLoading.cpp
    src/InputQueue.cpp
    src/Inventory.cpp
    src/ItemUse.cpp
    src/Magazines.cpp
    src/IpRateLimiter.cpp
    src/HostOrders.cpp
    src/ShutdownSignals.cpp
    src/SipHash.cpp
    src/TokenBucket.cpp
    src/Vitals.cpp
    src/boss/BossLair.cpp
    src/boss/BossBody.cpp
    src/boss/BossMotion.cpp
    src/boss/BossSenses.cpp
    src/boss/BrawlerBlows.cpp
    src/boss/BrawlerBrain.cpp
    src/boss/sheets/BrawlerSheets.cpp
    src/boss/sheets/Decontamineur.cpp
    src/boss/sheets/Foreur.cpp
    src/boss/sheets/Fourgon.cpp
    src/boss/sheets/Mere.cpp
    src/boss/SentinelAttacks.cpp
    src/boss/SentinelBrain.cpp
    src/boss/Sight.cpp
    src/boss/WeaponReach.cpp
    src/boss/WeaponStrike.cpp
    src/death/Death.cpp
    src/death/DroppedBags.cpp
    src/exploration/Explorer.cpp
    src/fauna/AnimalMotion.cpp
    src/fauna/AnimalSenses.cpp
    src/fauna/AnimalStrike.cpp
    src/fauna/BirdBrain.cpp
    src/fauna/CalmBrain.cpp
    src/fauna/FaunaField.cpp
    src/fauna/FightBrain.cpp
    src/fauna/TimidBrain.cpp
    src/exploration/WorldMap.cpp
    src/persistence/SaveStore.cpp
    src/persistence/Sqlite.cpp
    src/sky/Sky.cpp
    src/survival/Exposure.cpp
    src/survival/GasMask.cpp
    src/stations/StationField.cpp
    src/quest/QuestLog.cpp
    src/quest/WagonRide.cpp
    src/story/ClueField.cpp
    src/story/ClueReading.cpp
    src/story/Journal.cpp
    src/story/SurvivorRoster.cpp
    src/ResourceLoading.cpp
    src/WorldLoading.cpp
    src/resources/BonusLoot.cpp
    src/resources/HarvestReach.cpp
    src/resources/Harvesting.cpp
    src/resources/ResourceField.cpp
    src/resources/CaveLoot.cpp
    src/resources/ResourceScatter.cpp
)
target_include_directories(odyssee_server_core PUBLIC ${CMAKE_CURRENT_SOURCE_DIR}/src)
# Un fil à part attend la fermeture de l'entrée standard (serveur du solo).
find_package(Threads REQUIRED)
target_link_libraries(odyssee_server_core PUBLIC odyssee::shared Threads::Threads PRIVATE odyssee::sqlite)
odyssee_set_options(odyssee_server_core)

# L'exécutable ne fait qu'assembler.
add_executable(odyssee_server src/main.cpp)
target_link_libraries(odyssee_server PRIVATE odyssee_server_core)
odyssee_set_options(odyssee_server)

# Binaire de déploiement (homelab) : lié en statique, il ne dépend pas de la version de la glibc
# du conteneur. Possible car le serveur n'utilise ni DNS ni comptes système (NSS).
if(ODYSSEE_STATIC_SERVER AND CMAKE_SYSTEM_NAME STREQUAL "Linux")
    target_link_options(odyssee_server PRIVATE -static)
endif()
