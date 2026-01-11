# -*- coding: utf-8 -*-
"""
ChatBot base class for MccPy.

This is the main class that users should extend to create their own bots.
It provides all command methods and event callbacks.
"""

from typing import Any, Dict, List, Optional, TYPE_CHECKING
from concurrent.futures import Future

from .types import Location, Entity, Item, MapIcon
from .types.enums import Direction, Hand, InteractType, EntityActionType, WindowActionType
from .types.enums import CommandBlockMode, CommandBlockFlags
from .commands.base import (
    Command,
    LogToConsoleCommand,
    LogDebugToConsoleCommand,
    LogToConsoleTranslatedCommand,
    LogDebugToConsoleTranslatedCommand,
    ReconnectToTheServerCommand,
    DisconnectAndExitCommand,
    RunScriptCommand,
    GetTerrainEnabledCommand,
    SetTerrainEnabledCommand,
    GetEntityHandlingEnabledCommand,
    SneakCommand,
    SendEntityActionCommand,
    GetCurrentLocationCommand,
    MoveToLocationCommand,
    ClientIsMovingCommand,
    LookAtLocationCommand,
    DigBlockCommand,
    SendPlaceBlockCommand,
    GetWorldCommand,
    GetTimestampCommand,
    GetEntitiesCommand,
    InteractEntityCommand,
    SendAnimationCommand,
    GetUsernameCommand,
    GetUserUUIDCommand,
    GetGamemodeCommand,
    GetYawCommand,
    GetPitchCommand,
    GetOnlinePlayersCommand,
    GetOnlinePlayersWithUUIDCommand,
    GetPlayersLatencyCommand,
    GetServerHostCommand,
    GetServerPortCommand,
    GetServerTPSCommand,
    GetProtocolVersionCommand,
    GetMaxChatMessageLengthCommand,
    GetInventoryEnabledCommand,
    GetPlayerInventoryCommand,
    GetInventoriesCommand,
    SetSlotCommand,
    GetCurrentSlotCommand,
    ChangeSlotCommand,
    WindowActionCommand,
    ClearInventoriesCommand,
    CloseInventoryCommand,
    UseItemInHandCommand,
    CreativeGiveCommand,
    CreativeDeleteCommand,
    RespawnCommand,
    UpdateSignCommand,
    SelectTradeCommand,
    UpdateCommandBlockCommand,
)

if TYPE_CHECKING:
    from .client import MccClient
    from .command_queue import CommandQueue


class ChatBot:
    """
    Base class for MCC chat bots.
    
    Users should extend this class and override event methods to handle
    game events. Command methods are provided to interact with the game.
    
    All command methods are synchronous and use the command queue to
    ensure sequential execution.
    
    Example:
        class MyBot(ChatBot):
            def on_game_joined(self):
                print("Game joined!")
                location = self.get_current_location()
                print(f"Location: {location}")
            
            def on_chat_public(self, username, message, raw_text):
                print(f"{username}: {message}")
    """
    
    def __init__(self):
        """Initialize the ChatBot."""
        self._client: Optional['MccClient'] = None
        self._command_queue: Optional['CommandQueue'] = None
    
    def set_client(self, client: 'MccClient') -> None:
        """
        Set the client reference. Called by MccClient.
        
        Args:
            client: The MccClient instance.
        """
        self._client = client
        self._command_queue = client.get_command_queue()
    
    # ========================================================================
    # Internal Methods
    # ========================================================================
    
    def _send_command(self, command: Command, timeout: Optional[float] = None) -> Any:
        """
        Send a command and wait for the result.
        
        Args:
            command: The command to send.
            timeout: Optional timeout override.
        
        Returns:
            The command result.
        
        Raises:
            TimeoutError: If the command times out.
            Exception: If the command fails.
        """
        if not self._command_queue:
            raise RuntimeError("ChatBot is not connected to a client")
        
        future = self._command_queue.enqueue(
            command.get_request_id(),
            command.to_json(),
            timeout
        )
        return future.result()
    
    def _info(self, message: str) -> None:
        """Log an info message."""
        if self._client:
            self._client.info(message)
    
    def _warn(self, message: str) -> None:
        """Log a warning message."""
        if self._client:
            self._client.warn(message)
    
    def _error(self, message: str) -> None:
        """Log an error message."""
        if self._client:
            self._client.error(message)
    
    def _debug(self, message: str) -> None:
        """Log a debug message."""
        if self._client:
            self._client.debug(message)
    
    # ========================================================================
    # Logging Commands
    # ========================================================================
    
    def log_to_console(self, message: str) -> bool:
        """
        Log a message to MCC console.
        
        Args:
            message: Message to log.
        
        Returns:
            True if successful.
        """
        return self._send_command(LogToConsoleCommand(message))
    
    def log_debug_to_console(self, message: str) -> bool:
        """
        Log a debug message to MCC console.
        
        Args:
            message: Message to log.
        
        Returns:
            True if successful.
        """
        return self._send_command(LogDebugToConsoleCommand(message))
    
    def log_to_console_translated(self, message: str) -> bool:
        """
        Log a translated message to MCC console.
        
        Args:
            message: Translation key.
        
        Returns:
            True if successful.
        """
        return self._send_command(LogToConsoleTranslatedCommand(message))
    
    def log_debug_to_console_translated(self, message: str) -> bool:
        """
        Log a translated debug message to MCC console.
        
        Args:
            message: Translation key.
        
        Returns:
            True if successful.
        """
        return self._send_command(LogDebugToConsoleTranslatedCommand(message))
    
    # ========================================================================
    # Connection Commands
    # ========================================================================
    
    def reconnect_to_the_server(self, extra_attempts: int = -1, 
                                delay_seconds: int = 5) -> bool:
        """
        Reconnect to the Minecraft server.
        
        Args:
            extra_attempts: Number of extra attempts (-1 for unlimited).
            delay_seconds: Delay between attempts.
        
        Returns:
            True if successful.
        """
        return self._send_command(
            ReconnectToTheServerCommand(extra_attempts, delay_seconds)
        )
    
    def disconnect_and_exit(self) -> bool:
        """
        Disconnect from server and exit MCC.
        
        Returns:
            True if successful.
        """
        return self._send_command(DisconnectAndExitCommand())
    
    def run_script(self, script_name: str) -> bool:
        """
        Run a MCC C# script.
        
        Args:
            script_name: Name of the script to run.
        
        Returns:
            True if successful.
        """
        return self._send_command(RunScriptCommand(script_name))
    
    # ========================================================================
    # Terrain Commands
    # ========================================================================
    
    def get_terrain_enabled(self) -> bool:
        """
        Check if terrain handling is enabled.
        
        Returns:
            True if terrain handling is enabled.
        """
        return self._send_command(GetTerrainEnabledCommand())
    
    def set_terrain_enabled(self, enabled: bool) -> bool:
        """
        Enable or disable terrain handling.
        
        Args:
            enabled: Whether to enable terrain handling.
        
        Returns:
            True if successful.
        """
        return self._send_command(SetTerrainEnabledCommand(enabled))
    
    def get_entity_handling_enabled(self) -> bool:
        """
        Check if entity handling is enabled.
        
        Returns:
            True if entity handling is enabled.
        """
        return self._send_command(GetEntityHandlingEnabledCommand())
    
    # ========================================================================
    # Movement Commands
    # ========================================================================
    
    def sneak(self, toggle: bool) -> bool:
        """
        Toggle sneaking.
        
        Args:
            toggle: True to start sneaking, False to stop.
        
        Returns:
            True if successful.
        """
        return self._send_command(SneakCommand(toggle))
    
    def send_entity_action(self, action_type: EntityActionType) -> bool:
        """
        Send an entity action.
        
        Args:
            action_type: The action type to send.
        
        Returns:
            True if successful.
        """
        return self._send_command(SendEntityActionCommand(int(action_type)))
    
    def get_current_location(self) -> Location:
        """
        Get current bot location.
        
        Returns:
            Current location.
        """
        result = self._send_command(GetCurrentLocationCommand())
        return Location.from_dict(result) if isinstance(result, dict) else result
    
    def move_to_location(self, location: Location, 
                         allow_unsafe: bool = False,
                         allow_direct_teleport: bool = False,
                         max_offset: int = 0,
                         min_offset: int = 0) -> bool:
        """
        Move to a location in the world.
        
        Args:
            location: Target location.
            allow_unsafe: Allow unsafe paths.
            allow_direct_teleport: Allow direct teleportation.
            max_offset: Maximum offset from target.
            min_offset: Minimum offset from target.
        
        Returns:
            True if successful.
        """
        return self._send_command(MoveToLocationCommand(
            location.x, location.y, location.z,
            allow_unsafe, allow_direct_teleport, max_offset, min_offset
        ))
    
    def client_is_moving(self) -> bool:
        """
        Check if the bot is currently moving.
        
        Returns:
            True if moving.
        """
        return self._send_command(ClientIsMovingCommand())
    
    def look_at_location(self, location: Location) -> bool:
        """
        Make the bot look at a specific location.
        
        Args:
            location: Location to look at.
        
        Returns:
            True if successful.
        """
        return self._send_command(LookAtLocationCommand(
            location.x, location.y, location.z
        ))
    
    # ========================================================================
    # Block Commands
    # ========================================================================
    
    def dig_block(self, location: Location, 
                  swing_arms: bool = True,
                  look_at_block: bool = True) -> bool:
        """
        Dig a block at the specified location.
        
        Args:
            location: Block location.
            swing_arms: Whether to swing arms.
            look_at_block: Whether to look at the block.
        
        Returns:
            True if successful.
        """
        return self._send_command(DigBlockCommand(
            location.x, location.y, location.z,
            swing_arms, look_at_block
        ))
    
    def send_place_block(self, location: Location, 
                         direction: Direction,
                         hand: Hand = Hand.MAIN_HAND) -> bool:
        """
        Place a block at the specified location.
        
        Args:
            location: Block location.
            direction: Block face direction.
            hand: Which hand to use.
        
        Returns:
            True if successful.
        """
        return self._send_command(SendPlaceBlockCommand(
            location.x, location.y, location.z,
            int(direction), int(hand)
        ))
    
    # ========================================================================
    # World Commands
    # ========================================================================
    
    def get_world(self) -> Dict[str, Any]:
        """
        Get world information.
        
        Returns:
            World information dictionary.
        """
        return self._send_command(GetWorldCommand())
    
    def get_timestamp(self) -> str:
        """
        Get current timestamp.
        
        Returns:
            Timestamp string (yyyy-MM-dd HH:mm:ss).
        """
        return self._send_command(GetTimestampCommand())
    
    # ========================================================================
    # Entity Commands
    # ========================================================================
    
    def get_entities(self) -> List[Entity]:
        """
        Get entities around the player.
        
        Returns:
            List of entities.
        """
        result = self._send_command(GetEntitiesCommand())
        if isinstance(result, list):
            return [Entity.from_dict(e) if isinstance(e, dict) else e for e in result]
        return result or []
    
    def interact_entity(self, entity_id: int,
                        interaction_type: InteractType,
                        hand: Hand = Hand.MAIN_HAND) -> bool:
        """
        Interact with an entity.
        
        Args:
            entity_id: Entity ID.
            interaction_type: Type of interaction.
            hand: Which hand to use.
        
        Returns:
            True if successful.
        """
        return self._send_command(InteractEntityCommand(
            entity_id, int(interaction_type), int(hand)
        ))
    
    def send_animation(self, hand: Hand = Hand.MAIN_HAND) -> bool:
        """
        Send an animation (e.g., hand swing).
        
        Args:
            hand: Which hand to animate.
        
        Returns:
            True if successful.
        """
        return self._send_command(SendAnimationCommand(int(hand)))
    
    # ========================================================================
    # Player Info Commands
    # ========================================================================
    
    def get_username(self) -> str:
        """
        Get current username.
        
        Returns:
            Username string.
        """
        return self._send_command(GetUsernameCommand())
    
    def get_user_uuid(self) -> str:
        """
        Get current user UUID.
        
        Returns:
            UUID string.
        """
        return self._send_command(GetUserUUIDCommand())
    
    def get_gamemode(self) -> str:
        """
        Get current game mode.
        
        Returns:
            Game mode string.
        """
        return self._send_command(GetGamemodeCommand())
    
    def get_yaw(self) -> float:
        """
        Get current yaw angle.
        
        Returns:
            Yaw angle.
        """
        return self._send_command(GetYawCommand())
    
    def get_pitch(self) -> float:
        """
        Get current pitch angle.
        
        Returns:
            Pitch angle.
        """
        return self._send_command(GetPitchCommand())
    
    def get_online_players(self) -> List[str]:
        """
        Get list of online players.
        
        Returns:
            List of player names.
        """
        return self._send_command(GetOnlinePlayersCommand()) or []
    
    def get_online_players_with_uuid(self) -> Dict[str, str]:
        """
        Get list of online players with their UUIDs.
        
        Returns:
            Dictionary of UUID -> player name.
        """
        return self._send_command(GetOnlinePlayersWithUUIDCommand()) or {}
    
    def get_players_latency(self) -> Dict[str, int]:
        """
        Get players' latency information.
        
        Returns:
            Dictionary of player name -> latency.
        """
        return self._send_command(GetPlayersLatencyCommand()) or {}
    
    # ========================================================================
    # Server Info Commands
    # ========================================================================
    
    def get_server_host(self) -> str:
        """
        Get server host address.
        
        Returns:
            Server host string.
        """
        return self._send_command(GetServerHostCommand())
    
    def get_server_port(self) -> int:
        """
        Get server port.
        
        Returns:
            Server port number.
        """
        return self._send_command(GetServerPortCommand())
    
    def get_server_tps(self) -> float:
        """
        Get server TPS.
        
        Returns:
            Server TPS value.
        """
        return self._send_command(GetServerTPSCommand())
    
    def get_protocol_version(self) -> int:
        """
        Get protocol version.
        
        Returns:
            Protocol version number.
        """
        return self._send_command(GetProtocolVersionCommand())
    
    def get_max_chat_message_length(self) -> int:
        """
        Get maximum chat message length.
        
        Returns:
            Maximum message length.
        """
        return self._send_command(GetMaxChatMessageLengthCommand())
    
    # ========================================================================
    # Inventory Commands
    # ========================================================================
    
    def get_inventory_enabled(self) -> bool:
        """
        Check if inventory handling is enabled.
        
        Returns:
            True if enabled.
        """
        return self._send_command(GetInventoryEnabledCommand())
    
    def get_player_inventory(self) -> Dict[str, Any]:
        """
        Get player inventory.
        
        Returns:
            Inventory data.
        """
        return self._send_command(GetPlayerInventoryCommand())
    
    def get_inventories(self) -> List[Dict[str, Any]]:
        """
        Get all open inventories.
        
        Returns:
            List of inventory data.
        """
        return self._send_command(GetInventoriesCommand()) or []
    
    def set_slot(self, slot_id: int) -> bool:
        """
        Set active hotbar slot.
        
        Args:
            slot_id: Slot ID (0-8).
        
        Returns:
            True if successful.
        """
        return self._send_command(SetSlotCommand(slot_id))
    
    def get_current_slot(self) -> int:
        """
        Get current active hotbar slot.
        
        Returns:
            Current slot ID.
        """
        return self._send_command(GetCurrentSlotCommand())
    
    def change_slot(self, slot_id: int) -> bool:
        """
        Change active hotbar slot.
        
        Args:
            slot_id: Slot ID (0-8).
        
        Returns:
            True if successful.
        """
        return self._send_command(ChangeSlotCommand(slot_id))
    
    def window_action(self, window_id: int, slot_id: int,
                      action_type: WindowActionType) -> bool:
        """
        Perform inventory window action.
        
        Args:
            window_id: Window ID.
            slot_id: Slot ID.
            action_type: Action type.
        
        Returns:
            True if successful.
        """
        return self._send_command(WindowActionCommand(
            window_id, slot_id, int(action_type)
        ))
    
    def clear_inventories(self) -> bool:
        """
        Clear inventory list.
        
        Returns:
            True if successful.
        """
        return self._send_command(ClearInventoriesCommand())
    
    def close_inventory(self, window_id: int) -> bool:
        """
        Close an inventory.
        
        Args:
            window_id: Window ID.
        
        Returns:
            True if successful.
        """
        return self._send_command(CloseInventoryCommand(window_id))
    
    def use_item_in_hand(self) -> bool:
        """
        Use item in hand.
        
        Returns:
            True if successful.
        """
        return self._send_command(UseItemInHandCommand())
    
    # ========================================================================
    # Creative Mode Commands
    # ========================================================================
    
    def creative_give(self, slot: int, item_type: int, 
                      count: int, nbt: str = None) -> bool:
        """
        Give item in creative mode.
        
        Args:
            slot: Inventory slot.
            item_type: Item type ID.
            count: Item count.
            nbt: Optional NBT data.
        
        Returns:
            True if successful.
        """
        return self._send_command(CreativeGiveCommand(slot, item_type, count, nbt))
    
    def creative_delete(self, slot: int) -> bool:
        """
        Delete item in creative mode.
        
        Args:
            slot: Inventory slot.
        
        Returns:
            True if successful.
        """
        return self._send_command(CreativeDeleteCommand(slot))
    
    # ========================================================================
    # Other Commands
    # ========================================================================
    
    def respawn(self) -> bool:
        """
        Respawn the bot.
        
        Returns:
            True if successful.
        """
        return self._send_command(RespawnCommand())
    
    def update_sign(self, location: Location,
                    line1: str, line2: str, line3: str, line4: str) -> bool:
        """
        Update a sign's text.
        
        Args:
            location: Sign location.
            line1: First line text.
            line2: Second line text.
            line3: Third line text.
            line4: Fourth line text.
        
        Returns:
            True if successful.
        """
        return self._send_command(UpdateSignCommand(
            location.x, location.y, location.z,
            line1, line2, line3, line4
        ))
    
    def select_trade(self, selected_slot: int) -> bool:
        """
        Select a villager trade.
        
        Args:
            selected_slot: Trade slot index.
        
        Returns:
            True if successful.
        """
        return self._send_command(SelectTradeCommand(selected_slot))
    
    def update_command_block(self, location: Location,
                             command: str,
                             mode: CommandBlockMode,
                             flags: CommandBlockFlags) -> bool:
        """
        Update a command block.
        
        Args:
            location: Command block location.
            command: Command string.
            mode: Command block mode.
            flags: Command block flags.
        
        Returns:
            True if successful.
        """
        return self._send_command(UpdateCommandBlockCommand(
            location.x, location.y, location.z,
            command, int(mode), int(flags)
        ))
    
    # ========================================================================
    # Event Callbacks - Override these in your bot
    # ========================================================================
    
    def on_initialize(self) -> None:
        """Called when the bot is initialized and connected."""
        pass
    
    def on_destroy(self) -> None:
        """Called when the bot is destroyed/disconnected."""
        pass
    
    def on_event_error(self, event: str, error: str) -> None:
        """
        Called when an event processing error occurs.
        
        Args:
            event: Event name.
            error: Error message.
        """
        pass
    
    def on_unhandled_event(self, event: str, data: Any) -> None:
        """
        Called when an unhandled event is received.
        
        Args:
            event: Event name.
            data: Event data.
        """
        pass
    
    def on_game_joined(self) -> None:
        """Called when the bot joins the game."""
        pass
    
    def on_block_break_animation(self, entity: Entity, 
                                  location: Location, stage: int) -> None:
        """
        Called when a block break animation is played.
        
        Args:
            entity: Entity breaking the block.
            location: Block location.
            stage: Animation stage.
        """
        pass
    
    def on_entity_animation(self, entity: Entity, animation: int) -> None:
        """
        Called when an entity animation is played.
        
        Args:
            entity: Entity playing the animation.
            animation: Animation ID.
        """
        pass
    
    def on_chat_private(self, sender: str, message: str, raw_text: str) -> None:
        """
        Called when a private message is received.
        
        Args:
            sender: Sender username.
            message: Message content.
            raw_text: Raw message text.
        """
        pass
    
    def on_chat_public(self, username: str, message: str, raw_text: str) -> None:
        """
        Called when a public chat message is received.
        
        Args:
            username: Sender username.
            message: Message content.
            raw_text: Raw message text.
        """
        pass
    
    def on_teleport_request(self, sender: str, raw_text: str) -> None:
        """
        Called when a teleport request is received.
        
        Args:
            sender: Sender username.
            raw_text: Raw message text.
        """
        pass
    
    def on_chat_raw(self, text: str, json_data: Any) -> None:
        """
        Called when any chat message is received.
        
        Args:
            text: Message text.
            json_data: Raw JSON data.
        """
        pass
    
    def on_disconnect(self, reason: str, message: str) -> None:
        """
        Called when disconnected from the server.
        
        Args:
            reason: Disconnect reason.
            message: Disconnect message.
        """
        pass
    
    def on_player_property(self, prop: Dict[str, Any]) -> None:
        """
        Called when player properties are updated.
        
        Args:
            prop: Property dictionary.
        """
        pass
    
    def on_server_tps_update(self, tps: float) -> None:
        """
        Called when server TPS is updated.
        
        Args:
            tps: Server TPS value.
        """
        pass
    
    def on_time_update(self, world_age: int, time_of_day: int) -> None:
        """
        Called when world time is updated.
        
        Args:
            world_age: World age in ticks.
            time_of_day: Time of day.
        """
        pass
    
    def on_entity_move(self, entity: Entity) -> None:
        """
        Called when an entity moves.
        
        Args:
            entity: The moving entity.
        """
        pass
    
    def on_internal_command(self, command: str, 
                            parameters: str, result: str) -> None:
        """
        Called when an internal MCC command is executed.
        
        Args:
            command: Command string.
            parameters: Command parameters.
            result: Command result.
        """
        pass
    
    def on_entity_spawn(self, entity: Entity) -> None:
        """
        Called when an entity spawns.
        
        Args:
            entity: The spawned entity.
        """
        pass
    
    def on_entity_despawn(self, entity: Entity) -> None:
        """
        Called when an entity despawns.
        
        Args:
            entity: The despawned entity.
        """
        pass
    
    def on_held_item_change(self, item_slot: int) -> None:
        """
        Called when held item changes.
        
        Args:
            item_slot: New slot ID.
        """
        pass
    
    def on_health_update(self, health: float, food: int) -> None:
        """
        Called when health is updated.
        
        Args:
            health: Current health.
            food: Current food level.
        """
        pass
    
    def on_explosion(self, location: Location, 
                     strength: float, record_count: int) -> None:
        """
        Called when an explosion occurs.
        
        Args:
            location: Explosion location.
            strength: Explosion strength.
            record_count: Number of affected blocks.
        """
        pass
    
    def on_set_experience(self, experience_bar: float, 
                          level: int, total_experience: int) -> None:
        """
        Called when experience is updated.
        
        Args:
            experience_bar: Experience bar progress (0-1).
            level: Current level.
            total_experience: Total experience.
        """
        pass
    
    def on_gamemode_update(self, player_name: str, 
                           uuid: str, game_mode: str) -> None:
        """
        Called when game mode is updated.
        
        Args:
            player_name: Player name.
            uuid: Player UUID.
            game_mode: New game mode.
        """
        pass
    
    def on_latency_update(self, player_name: str, 
                          uuid: str, latency: int) -> None:
        """
        Called when player latency is updated.
        
        Args:
            player_name: Player name.
            uuid: Player UUID.
            latency: Latency in ms.
        """
        pass
    
    def on_map_data(self, map_id: int, scale: int,
                    tracking_position: bool, locked: bool,
                    icons: List[MapIcon], columns_updated: int,
                    rows_updated: int, map_column_x: int,
                    map_row_z: int, colors: List[int]) -> None:
        """
        Called when map data is received.
        
        Args:
            map_id: Map ID.
            scale: Map scale.
            tracking_position: Whether tracking position.
            locked: Whether map is locked.
            icons: Map icons.
            columns_updated: Columns updated.
            rows_updated: Rows updated.
            map_column_x: Map column X.
            map_row_z: Map row Z.
            colors: Color data.
        """
        pass
    
    def on_trade_list(self, window_id: int, 
                      trades: Any, villager_info: Any) -> None:
        """
        Called when trade list is received.
        
        Args:
            window_id: Window ID.
            trades: Trade list.
            villager_info: Villager information.
        """
        pass
    
    def on_title(self, action: str, title_text: str,
                 subtitle_text: str, action_bar_text: str,
                 fade_in: int, stay: int, raw_json: Any) -> None:
        """
        Called when a title is displayed.
        
        Args:
            action: Title action.
            title_text: Title text.
            subtitle_text: Subtitle text.
            action_bar_text: Action bar text.
            fade_in: Fade in duration.
            stay: Stay duration.
            raw_json: Raw JSON data.
        """
        pass
    
    def on_entity_equipment(self, entity: Entity, 
                            slot: int, item: Item) -> None:
        """
        Called when entity equipment changes.
        
        Args:
            entity: The entity.
            slot: Equipment slot.
            item: New item.
        """
        pass
    
    def on_entity_effect(self, entity: Entity, effect: str,
                         amplifier: int, duration: int, flags: int) -> None:
        """
        Called when an entity effect is applied.
        
        Args:
            entity: The entity.
            effect: Effect name.
            amplifier: Effect amplifier.
            duration: Effect duration.
            flags: Effect flags.
        """
        pass
    
    def on_scoreboard_objective(self, objective_name: str, mode: int,
                                 objective_value: str, type_: int,
                                 raw_json: Any) -> None:
        """
        Called when a scoreboard objective is updated.
        
        Args:
            objective_name: Objective name.
            mode: Update mode.
            objective_value: Objective value.
            type_: Objective type.
            raw_json: Raw JSON data.
        """
        pass
    
    def on_update_score(self, entity_name: str, action: int,
                        objective_name: str, type_: int) -> None:
        """
        Called when a score is updated.
        
        Args:
            entity_name: Entity name.
            action: Update action.
            objective_name: Objective name.
            type_: Score type.
        """
        pass
    
    def on_inventory_update(self, inventory_id: int) -> None:
        """
        Called when an inventory is updated.
        
        Args:
            inventory_id: Inventory ID.
        """
        pass
    
    def on_inventory_open(self, inventory_id: int) -> None:
        """
        Called when an inventory is opened.
        
        Args:
            inventory_id: Inventory ID.
        """
        pass
    
    def on_inventory_close(self, inventory_id: int) -> None:
        """
        Called when an inventory is closed.
        
        Args:
            inventory_id: Inventory ID.
        """
        pass
    
    def on_player_join(self, uuid: str, name: str) -> None:
        """
        Called when a player joins the server.
        
        Args:
            uuid: Player UUID.
            name: Player name.
        """
        pass
    
    def on_player_leave(self, uuid: str, name: str) -> None:
        """
        Called when a player leaves the server.
        
        Args:
            uuid: Player UUID.
            name: Player name.
        """
        pass
    
    def on_death(self) -> None:
        """Called when the bot dies."""
        pass
    
    def on_respawn(self) -> None:
        """Called when the bot respawns."""
        pass
    
    def on_entity_health(self, entity: Entity, health: float) -> None:
        """
        Called when an entity's health changes.
        
        Args:
            entity: The entity.
            health: New health value.
        """
        pass
    
    def on_entity_metadata(self, entity: Entity, 
                           metadata: Dict[str, Any]) -> None:
        """
        Called when entity metadata is updated.
        
        Args:
            entity: The entity.
            metadata: Metadata dictionary.
        """
        pass
    
    def on_player_status(self, status_id: int) -> None:
        """
        Called when player status changes.
        
        Args:
            status_id: Status ID.
        """
        pass
    
    def on_network_packet(self, packet_id: int, is_login: bool,
                          is_inbound: bool, packet_data: Any) -> None:
        """
        Called when a network packet is received.
        
        Args:
            packet_id: Packet ID.
            is_login: Whether during login phase.
            is_inbound: Whether inbound packet.
            packet_data: Packet data.
        """
        pass
