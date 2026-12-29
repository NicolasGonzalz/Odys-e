#include "GameWorld.hpp"

#include "odyssee/sim/Water.hpp"
#include "odyssee/world/WorldTerrain.hpp"

#include "ItemUse.hpp"
#include "resources/CaveLoot.hpp"
#include "resources/HarvestReach.hpp"

#include "odyssee/core/Log.hpp"
#include "odyssee/net/Quantize.hpp"
#include "odyssee/sim/ProvisionalGround.hpp"
#include "odyssee/sim/Replication.hpp"

#include <algorithm>
#include <limits>
#include <optional>
#include <utility>

namespace odyssee::server {

namespace {

constexpr log::Logger kLog{"server"};

/// Point d'apparition sans carte : la salle des capsules du centre de stase
/// (tools/worldgen/world_layout.json, centre_stase), posé sur le sol provisoire partagé avec le
/// client (sim/ProvisionalGround.hpp).
SpawnPoint provisionalSpawn() {
    return {{net::quantizePosition(1900.0f), net::quantizePosition(2602.0f),
             sim::provisionalGroundHeight()},
            net::quantizeYaw(270.0f)}; // vers le nord : face à la sortie, vers le monde
}

/// Les joueurs apparaissent côte à côte d'ouest en est, à 2 m d'écart (entre les capsules).
constexpr std::int32_t kSpawnSpacing = 2 * 256;
constexpr std::int32_t kSpawnClimb = 640; ///< 2,5 m : dénivelé accepté entre le point d'apparition et la place d'un joueur

/// Vrai si le tick suivant peut être deviné : le joueur a déjà envoyé un input, et on n'a pas
/// déjà trop deviné d'affilée (un client muet ne doit pas voir ses ticks avancer sans lui).
bool canGuess(net::Tick lastProcessedInput, std::uint32_t guessedInARow) {
    return lastProcessedInput != 0 && guessedInARow < GameWorld::kMaxGuessedInputs &&
           lastProcessedInput != std::numeric_limits<net::Tick>::max();
}

/// Input neutre : aucune touche de déplacement ni d'action, même orientation, et toujours
/// accroupi si le joueur l'était (il ne se relève pas tout seul).
net::InputCommand idleCommand(const sim::PlayerState& motion) {
    net::InputCommand command;
    command.yaw = motion.yaw;
    command.pitch = motion.pitch;
    if (motion.has(sim::kCrouched)) {
        command.buttons = static_cast<std::uint16_t>(net::InputButton::Crouch);
    }
    return command;
}

} // namespace

GameWorld::GameWorld()
    : GameWorld(std::make_unique<sim::FlatTerrain>(sim::provisionalGroundHeight()),
                provisionalSpawn()) {}

GameWorld::GameWorld(std::unique_ptr<const sim::Terrain> terrain, SpawnPoint spawn,
                     std::uint64_t worldFingerprint)
    : _terrain(std::move(terrain)), _movement(*_terrain, world::WorldTerrain::kPlayerRadius),
      _spawn(spawn), _worldFingerprint(worldFingerprint) {
    // T074 : la zone de départ est déjà sur la carte.
    (void)_worldMap.reveal(chunksAround(chunkOf(_spawn.position), kStartZoneChunks));
}

void GameWorld::syncPlayers(std::span<const ConnectedPlayer> connected) {
    for (net::PlayerId id = 0; id < kMaxPlayers; ++id) {
        const auto player = std::find_if(connected.begin(), connected.end(),
                                         [id](const ConnectedPlayer& p) { return p.id == id; });
        const PlayerControl* current = controlOf(id);
        if (player == connected.end()) {
            despawn(id);
        } else if (!current || current->generation != player->generation) {
            despawn(id); // place reprise par une autre connexion : on repart de zéro
            spawn(*player);
        }
    }
}

void GameWorld::receiveInputs(net::PlayerId player, const net::InputBatch& batch) {
    if (player < kMaxPlayers && _players[player]) {
        _registry.get<PlayerControl>(*_players[player])->inputs.push(batch);
    }
}

void GameWorld::step() {
    // Système « joueurs » : chaque entité pilotée par un joueur avance d'un tick, en butant sur
    // la carte et sur les ressources pleines.
    refreshObstacles();
    _registry.each<PlayerControl, Motion>([this](ecs::Entity, PlayerControl& control,
                                                 Motion& motion) { stepPlayer(control, motion); });

    stepWagons();

    // Systèmes « ciel » et « air » : l'heure et la météo, puis le froid et le gaz.
    stepSky();
    stepExposure();

    // Système « besoins vitaux » (T051) : faim et soif baissent, la vie suit. Courir coûte plus.
    _registry.each<Vitals, Motion>([](ecs::Entity, Vitals& vitals, const Motion& motion) {
        vitals = stepVitals(vitals, motion.state.has(sim::kSprinting));
    });

    // Systèmes « combat » (docs/COMBAT.md) : les boss et les animaux agissent, puis les joueurs frappent.
    stepBosses();
    stepAnimals();
    _registry.each<PlayerControl, Motion, WeaponArm>(
        [this](ecs::Entity, const PlayerControl& control, const Motion& motion, WeaponArm& arm) {
            fightWith(control, motion, arm);
        });

    // Systèmes « mort » (T052) : à 0 de vie, sac au sol et retour au point de repos ; puis on
    // ramasse les sacs sur lesquels on passe.
    killStarved();
    pickUpBags();

    // Systèmes « objets » (T047) : manger ce qu'on tient (touche E), fabrications en cours.
    _registry.each<PlayerControl, Vitals, Inventory>(
        [this](ecs::Entity, const PlayerControl& control, Vitals& vitals, Inventory& inventory) {
            useHeldItem(control, vitals, inventory);
        });
    _registry.each<PlayerControl, Crafting, Inventory>(
        [this](ecs::Entity, const PlayerControl& control, Crafting& crafting,
               Inventory& inventory) { craftFor(control, crafting, inventory); });

    // Système « postes » : poser, reprendre, coffres ouverts.
    stepStations();

    // Systèmes « ressources » (T044) : repousse, puis coups des joueurs qui récoltent.
    _resources.stepRegrowth(_registry);
    _registry.each<PlayerControl, Motion, Harvester>(
        [this](ecs::Entity, const PlayerControl& control, const Motion& motion,
               Harvester& harvester) { harvestWith(control, motion, harvester); });
    dropSpares();

    // Système « lecture » (T049) : un clic gauche sur un indice le lit.
    _registry.each<PlayerControl, Motion>(
        [this](ecs::Entity, const PlayerControl& control, const Motion& motion) {
            readAimedClue(control, motion);
        });

    // Système « exploration » (T074) : on mémorise ce qu'on voit, on le reporte à une table.
    _registry.each<PlayerControl, Motion, Explorer>(
        [this](ecs::Entity, const PlayerControl& control, const Motion& motion,
               Explorer& explorer) { explore(control, motion, explorer); });

    announceLooks();
}

void GameWorld::refreshObstacles() {
    auto obstacles = _resources.obstacles(_registry);
    _stations.appendObstacles(_registry, obstacles);
    _movement.setObstacles(std::move(obstacles));
}

void GameWorld::useHeldItem(const PlayerControl& control, Vitals& vitals, Inventory& inventory) {
    if ((control.pressedThisTick & static_cast<std::uint16_t>(net::InputButton::Use)) == 0) {
        return;
    }
    const std::uint16_t held = inventory.slots[control.lastCommand.heldSlot].item;
    if (useItem(inventory, control.lastCommand.heldSlot, vitals, _catalog)) {
        note(control.id, net::NoteKind::Consumed, held);
    } else {
        useWater(control, vitals, inventory);
    }
}

void GameWorld::useWater(const PlayerControl& control, Vitals& vitals, Inventory& inventory) {
    const sim::PlayerState& state = motionComponentOf(control.id)->state;
    if (sim::isWaterAhead(_movement, state.position, state.yaw) &&
        !fillContainer(inventory, control.lastCommand.heldSlot, _catalog)) {
        sipWater(vitals);
    }
}

void GameWorld::dropSpares() {
    for (const auto& [player, spare] : std::exchange(_spares, {})) {
        if (const Motion* motion = motionComponentOf(player); motion && spare.count > 0) {
            _bags.leave(_registry, motion->state.position, spare, player, _catalog);
        }
    }
}

void GameWorld::craftFor(const PlayerControl& control, Crafting& crafting, Inventory& inventory) {
    if (const auto done = stepCraft(crafting, inventory, _catalog)) {
        _outbox[control.id].push_back(net::CraftStatus{done->recipe, net::CraftOutcome::Done, 0});
        note(control.id, net::NoteKind::Crafted, done->recipe);
        _spares.emplace_back(control.id, done->spare);
        if (const auto step = _catalog.recipes()[done->recipe].milestone) {
            finishQuestCraft(control.id, *step);
        }
    }
}

void GameWorld::harvestWith(const PlayerControl& control, const Motion& motion,
                            Harvester& harvester) {
    if (harvester.cooldownTicks > 0) {
        --harvester.cooldownTicks;
    }
    if (harvester.cooldownTicks > 0 || !isHoldingPrimary(control)) {
        return;
    }
    // L'outil tenu (case active de la barre d'outils, T047) ; sinon mains nues.
    const Inventory* inventory = inventoryOf(control.id);
    const HeldTool tool =
        inventory ? heldToolOf(*inventory, control.lastCommand.heldSlot, _catalog) : kBareHands;
    const auto strike = _resources.strike(_registry, motion.state.position, motion.state.yaw, tool);
    if (!strike) {
        return;
    }
    harvester.cooldownTicks = strike->cooldownTicks;
    announceStrike(strike->node, control, motion);
    if (const auto node = resourceNode(strike->node)) {
        note(control.id, net::NoteKind::Harvested, node->type.value);
    }
    // Le gain va dans l'inventaire (T045) ; plein, le reste tombe au sol. Les bonus d'abord : rares,
    // ils passent avant le tout-venant.
    for (const Harvest& bonus : strike->bonuses) {
        const std::uint16_t missed = giveItem(control.id, bonus.item, bonus.count);
        _spares.emplace_back(control.id, data::ItemStack{bonus.item, missed});
        kLog.debug("joueur {} : trouvaille, {} objet n°{} (ressource {}, {} au sol)", control.id,
                   bonus.count, bonus.item.value, strike->node, missed);
    }
    const std::uint16_t lost = giveItem(control.id, strike->harvest.item, strike->harvest.count);
    _spares.emplace_back(control.id, data::ItemStack{strike->harvest.item, lost});
    kLog.debug("joueur {} : +{} objet n°{} (ressource {}, {} au sol)", control.id,
               strike->harvest.count, strike->harvest.item.value, strike->node, lost);
}

void GameWorld::announceStrike(net::EntityId resource, const PlayerControl& striker,
                               const Motion& where) {
    constexpr std::int64_t kRadius = ResourceField::kSnapshotRadius;
    for (net::PlayerId id = 0; id < kMaxPlayers; ++id) {
        const Motion* witness = _players[id] ? _registry.get<Motion>(*_players[id]) : nullptr;
        if (witness && horizontalDistanceSquared(witness->state.position, where.state.position) <=
                           kRadius * kRadius) {
            _outbox[id].push_back(net::ResourceStruck{resource, striker.id});
        }
    }
}

void GameWorld::killStarved() {
    // Les morts d'abord relevés, puis traités : poser un sac crée une entité, ce qu'on évite
    // pendant qu'on parcourt les composants.
    std::vector<ecs::Entity> dead;
    _registry.each<PlayerControl, Vitals>(
        [&dead](ecs::Entity entity, const PlayerControl&, const Vitals& vitals) {
            if (vitals.health == 0) {
                dead.push_back(entity);
            }
        });
    for (const ecs::Entity entity : dead) {
        die(entity);
    }
}

void GameWorld::die(ecs::Entity entity) {
    const PlayerControl* control = _registry.get<PlayerControl>(entity);
    Motion* motion = _registry.get<Motion>(entity);
    Inventory* inventory = _registry.get<Inventory>(entity);
    const RestPoint* rest = _registry.get<RestPoint>(entity);
    if (!control || !motion || !inventory || !rest) {
        return;
    }
    const BagContents contents{takeDroppedItems(*inventory, _catalog), control->id};
    const auto bag = _bags.drop(_registry, motion->state.position, contents);

    motion->state = sim::PlayerState{};
    motion->state.position = rest->position;
    motion->state.yaw = rest->yaw;
    if (Vitals* vitals = _registry.get<Vitals>(entity)) {
        *vitals = respawnVitals();
    }
    if (Crafting* crafting = _registry.get<Crafting>(entity)) {
        *crafting = Crafting{};
    }
    if (Harvester* harvester = _registry.get<Harvester>(entity)) {
        *harvester = Harvester{};
    }
    closeChest(control->id);
    _outbox[control->id].push_back(net::PlayerDied{bag.value_or(0)});
    giveTrialKit(control->id); // partie d'essai : on revient armé
    kLog.info("joueur {} mort ; sac {} laissé sur place", control->id, bag.value_or(0));
}

void GameWorld::pickUpBags() {
    _registry.each<PlayerControl, Motion, Inventory>(
        [this](ecs::Entity, const PlayerControl&, const Motion& motion, Inventory& inventory) {
            (void)_bags.pickUp(_registry, motion.state.position, inventory, _catalog);
        });
}

std::size_t GameWorld::addResources(data::ResourceCatalog types, const ScatterSettings& settings) {
    auto placed = scatterResources(*_terrain, _spawn.position, types.types(), settings);
    const auto loot = caveLoot(_lootMarkers, types);
    placed.insert(placed.end(), loot.begin(), loot.end());
    return addResources(std::move(types), placed);
}

std::size_t GameWorld::addResources(data::ResourceCatalog types,
                                    std::span<const PlacedResource> placed) {
    _resources.setTypes(std::move(types));
    return _resources.spawn(_registry, placed);
}

std::optional<ResourceNode> GameWorld::resourceNode(net::EntityId id) const {
    const std::span<const ecs::Entity> nodes = _resources.nodes();
    const std::size_t index = std::size_t{id} - net::kFirstResourceEntity;
    if (id < net::kFirstResourceEntity || index >= nodes.size()) {
        return std::nullopt;
    }
    const ResourceNode* node = _registry.get<ResourceNode>(nodes[index]);
    return node ? std::optional<ResourceNode>(*node) : std::nullopt;
}

void GameWorld::stepPlayer(PlayerControl& control, Motion& motion) const {
    control.pressedThisTick = 0;
    if (const auto input = control.inputs.pop()) {
        apply(control, motion, input->command, input->tick);
        control.guessedInARow = 0;
        catchUp(control, motion);
        return;
    }
    if (canGuess(control.lastProcessedInput, control.guessedInARow)) {
        // Tick manquant deviné : s'il arrive plus tard, la file l'ignorera.
        const net::Tick tick = control.lastProcessedInput + 1;
        control.inputs.skip(tick);
        apply(control, motion, control.lastCommand, tick);
        ++control.guessedInARow;
        return;
    }
    // Rien de plausible à rejouer : le joueur subit quand même la simulation (gravité, arrêt).
    motion.state = sim::step(motion.state, idleCommand(motion.state), _movement);
}

void GameWorld::catchUp(PlayerControl& control, Motion& motion) const {
    // Trop d'inputs en attente (après une coupure, le client a continué de jouer) : on en
    // applique un de plus ce tick-ci, sinon le serveur garderait ce retard pour toujours.
    if (control.inputs.size() >= kCatchUpBacklog) {
        if (const auto extra = control.inputs.pop()) {
            apply(control, motion, extra->command, extra->tick);
        }
    }
}

void GameWorld::apply(PlayerControl& control, Motion& motion, const net::InputCommand& command,
                      net::Tick tick) const {
    motion.state = sim::step(motion.state, command, _movement);
    control.pressedThisTick = static_cast<std::uint16_t>(
        control.pressedThisTick | (command.buttons & ~control.lastCommand.buttons));
    control.lastCommand = command;
    control.lastProcessedInput = tick;
}

net::Snapshot GameWorld::snapshotFor(net::PlayerId player, net::Tick serverTick) const {
    net::Snapshot snapshot{serverTick, 0, {}, {}, {}};
    if (const PlayerControl* own = controlOf(player)) {
        snapshot.lastProcessedInput = own->lastProcessedInput;
        snapshot.self = sim::toOwnMotion(motionComponentOf(player)->state);
        snapshot.vitals = ownVitalsOf(player);
    }
    for (net::PlayerId id = 0; id < kMaxPlayers; ++id) {
        if (const Motion* motion = motionComponentOf(id)) {
            // Entités 0 à kMaxPlayers - 1 : les joueurs (numéro d'entité = numéro de joueur).
            snapshot.entities.push_back(sim::toEntity(id, motion->state));
        }
    }
    if (const Motion* own = motionComponentOf(player)) {
        for (const BossLair& lair : _bosses) {
            appendBoss(lair, own->state.position, snapshot.entities);
        }
        _fauna.appendNearby(own->state.position, snapshot.entities, kMaxSnapshotEntities);
        // Puis les sacs proches (T052), les indices (T049), et les ressources proches (T044) dans
        // la place qui reste.
        _bags.appendNearby(_registry, own->state.position, snapshot.entities, kMaxSnapshotEntities);
        _stations.appendNearby(_registry, own->state.position, snapshot.entities,
                               kMaxSnapshotEntities);
        const auto reader = survivorOf(player);
        _clues.appendNearby(
            _registry, own->state.position,
            [this, reader](data::ClueId clue) { return clueReadBy(clue, reader); },
            snapshot.entities, kMaxSnapshotEntities);
        _resources.appendNearby(_registry, own->state.position, snapshot.entities,
                                kMaxSnapshotEntities);
    }
    return snapshot;
}

std::optional<sim::PlayerState> GameWorld::motionOf(net::PlayerId player) const {
    const Motion* motion = motionComponentOf(player);
    return motion ? std::optional<sim::PlayerState>(motion->state) : std::nullopt;
}

void GameWorld::startCraftFor(net::PlayerId player, std::uint16_t recipe) {
    Crafting& crafting = *_registry.get<Crafting>(*_players[player]);
    const net::CraftOutcome outcome =
        startCraft(crafting, *mutableInventoryOf(player), recipe, _catalog,
                   [&](data::Station station) { return isNearStation(player, station); },
                   [&](quest::Milestone step) { return _quest.canCraft(step); });
    const auto ticks = outcome == net::CraftOutcome::Started
                           ? static_cast<std::uint16_t>(crafting.ticksLeft)
                           : std::uint16_t{0};
    _outbox[player].push_back(net::CraftStatus{recipe, outcome, ticks});
    if (outcome == net::CraftOutcome::Started) {
        announceCraft(net::PlayerCrafting{player, recipe, ticks});
    }
}

void GameWorld::announceCraft(const net::PlayerCrafting& craft) {
    constexpr std::int64_t kRadius = 30 * 256; // au-delà, on ne distingue plus le geste
    const auto& where = motionComponentOf(craft.player)->state.position;
    for (net::PlayerId id = 0; id < kMaxPlayers; ++id) {
        const Motion* witness = id != craft.player ? motionComponentOf(id) : nullptr;
        if (witness && horizontalDistanceSquared(witness->state.position, where) <=
                           kRadius * kRadius) {
            _outbox[id].push_back(craft);
        }
    }
}

void GameWorld::receiveRequest(net::PlayerId player, const net::GameEvent& request) {
    Inventory* inventory = mutableInventoryOf(player);
    if (const auto* craft = std::get_if<net::CraftRequest>(&request); craft && inventory) {
        startCraftFor(player, craft->recipe);
        return;
    }
    if (const auto* use = std::get_if<net::UseStation>(&request); use && inventory) {
        useStation(player, use->station);
        return;
    }
    if (const auto* store = std::get_if<net::MoveChestItem>(&request)) {
        moveChestItem(player, *store);
        return;
    }
    if (const auto* mechanism = std::get_if<net::UseMechanism>(&request)) {
        useMechanism(player, mechanism->mechanism);
        return;
    }
    if (const auto* typed = std::get_if<net::EnterCode>(&request)) {
        enterCode(player, *typed);
        return;
    }
    if (const auto* choose = std::get_if<net::ChooseSurvivor>(&request)) {
        chooseSurvivor(player, data::SurvivorId{choose->survivor});
        return;
    }
    const auto* move = std::get_if<net::MoveItem>(&request);
    if (inventory && move && !moveItem(*inventory, move->from, move->to, _catalog)) {
        inventory->changed = true; // refusé : on renvoie l'état réel, le client se recale
    }
}

std::uint16_t GameWorld::giveItem(net::PlayerId player, data::ItemId item, std::uint16_t count) {
    Inventory* inventory = mutableInventoryOf(player);
    return inventory ? addItem(*inventory, item, count, _catalog) : count;
}

std::optional<net::InventoryContents> GameWorld::takeInventoryUpdate(net::PlayerId player) {
    Inventory* inventory = mutableInventoryOf(player);
    if (!inventory || !inventory->changed) {
        return std::nullopt;
    }
    inventory->changed = false;
    return toContents(*inventory);
}

std::vector<net::GameEvent> GameWorld::takeEvents(net::PlayerId player) {
    return player < kMaxPlayers ? std::exchange(_outbox[player], {})
                                : std::vector<net::GameEvent>{};
}

const Inventory* GameWorld::inventoryOf(net::PlayerId player) const {
    if (player >= kMaxPlayers || !_players[player]) {
        return nullptr;
    }
    return _registry.get<Inventory>(*_players[player]);
}

Inventory* GameWorld::mutableInventoryOf(net::PlayerId player) {
    if (player >= kMaxPlayers || !_players[player]) {
        return nullptr;
    }
    return _registry.get<Inventory>(*_players[player]);
}

std::optional<Vitals> GameWorld::vitalsOf(net::PlayerId player) const {
    if (player >= kMaxPlayers || !_players[player]) {
        return std::nullopt;
    }
    const Vitals* vitals = _registry.get<Vitals>(*_players[player]);
    return vitals ? std::optional<Vitals>(*vitals) : std::nullopt;
}

void GameWorld::setVitals(net::PlayerId player, const Vitals& vitals) {
    if (player < kMaxPlayers && _players[player]) {
        if (Vitals* current = _registry.get<Vitals>(*_players[player])) {
            *current = vitals;
        }
    }
}

std::optional<BagContents> GameWorld::bagContents(net::EntityId id) const {
    return _bags.contentsOf(_registry, id);
}

bool GameWorld::hasPlayer(net::PlayerId player) const {
    return controlOf(player) != nullptr;
}

std::size_t GameWorld::playerCount() const {
    return static_cast<std::size_t>(std::count_if(
        _players.begin(), _players.end(), [](const auto& entity) { return entity.has_value(); }));
}

std::array<std::int32_t, 3> GameWorld::spawnSpotOf(net::PlayerId player) const {
    // Décalage de -1,5 à +1,5 fois l'écart : les quatre joueurs centrés sur le point.
    const std::int32_t offset = (2 * std::int32_t{player} - 3) * kSpawnSpacing / 2;
    std::array<std::int32_t, 3> spot = _spawn.position;
    spot[0] += offset;

    // Sur une pente, le sol n'y est pas à la même hauteur : jamais sous le relief.
    const std::int32_t ground = _movement.groundBelow(spot[0], spot[1], spot[2] + kSpawnClimb);
    if (ground == sim::kNoGround) {
        return _spawn.position;
    }
    spot[2] = std::max(spot[2], ground);
    return spot;
}

void GameWorld::spawn(const ConnectedPlayer& player) {
    sim::PlayerState state;
    state.position = spawnSpotOf(player.id);
    state.yaw = _spawn.yaw;

    const ecs::Entity entity = _registry.create();
    _registry.add<Motion>(entity, Motion{state});
    _registry.add<Vitals>(entity); // plein de vie, rassasié, désaltéré
    _registry.add<Harvester>(entity);
    _registry.add<WeaponArm>(entity);
    _registry.add<Inventory>(entity); // vide ; envoyé au joueur dès le premier tick
    _registry.add<Crafting>(entity);
    _registry.add<Builder>(entity);
    _openChests[player.id].reset();
    _registry.add<RestPoint>(entity, RestPoint{state.position, state.yaw});
    _registry.add<Explorer>(entity);
    _registry.add<Exposure>(entity);
    _registry.add<Notebook>(entity);
    _beds[player.id].reset();
    _outbox[player.id].clear();
    PlayerControl control;
    control.id = player.id;
    control.generation = player.generation;
    control.name = player.name;
    control.saved = !player.name.empty() && !nameInUse(player.name);
    control.survivor = control.saved ? _roster.survivorOf(player.name) : std::nullopt;
    const bool saved = control.saved;
    _registry.add<PlayerControl>(entity, std::move(control));
    _players[player.id] = entity;
    // T053 : un joueur déjà venu retrouve sa position, ses besoins et son inventaire.
    if (const auto found = _absent.find(player.name); saved && found != _absent.end()) {
        restorePlayer(entity, found->second);
        _absent.erase(found);
    } else if (!_trial) {
        for (const std::string& key : _startingItems) {
            if (const auto item = _catalog.findItem(key)) {
                (void)giveItem(player.id, *item, 1);
            }
        }
    }
    greetStory(player.id); // T049 : son survivant, puis le journal
    greetMap(player.id);   // T074 : la carte commune et ses souvenirs
    greetNotes(player.id); // T078 : son carnet de survie
    greetQuest(player.id); // les étapes de la trame, et les artefacts au sol
    _outbox[player.id].push_back(toWorldSky(_sky));
    greetLooks(player.id); // à quoi ressemblent ceux qui sont déjà là
    giveTrialKit(player.id);
}

void GameWorld::despawn(net::PlayerId player) {
    if (_players[player]) {
        if (auto saved = capturePlayer(*_players[player])) { // T053 : gardé pour son retour
            _absent[saved->name] = std::move(*saved);
        }
        _registry.destroy(*_players[player]);
        _players[player].reset();
        _looks[player].reset();
        _openChests[player].reset();
    }
}

const PlayerControl* GameWorld::controlOf(net::PlayerId player) const {
    if (player >= kMaxPlayers || !_players[player]) {
        return nullptr;
    }
    return _registry.get<PlayerControl>(*_players[player]);
}

const Motion* GameWorld::motionComponentOf(net::PlayerId player) const {
    if (player >= kMaxPlayers || !_players[player]) {
        return nullptr;
    }
    return _registry.get<Motion>(*_players[player]);
}

} // namespace odyssee::server
