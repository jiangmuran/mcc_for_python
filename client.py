# -*- coding: utf-8 -*-
"""
MccClient - Main client class for connecting to MCC WebSocket server.
"""

import json
import threading
import time
from typing import Any, Dict, Optional

try:
    import websocket
except ImportError:
    raise ImportError(
        "websocket-client is required. Install it with: pip install websocket-client"
    )

from .states import States
from .disconnect_codes import DisconnectCodes
from .options import Options
from .command_queue import CommandQueue
from .chatbot import ChatBot
from .commands.base import AuthenticateCommand, ChangeSessionIdCommand
from .logging.log_levels import LogLevel
from .types import Location, Entity, Item, MapIcon


class MccClient:
    """
    Main client class for connecting to MCC WebSocket server.
    
    This class manages the WebSocket connection, command queue,
    and event dispatching.
    
    Example:
        options = Options(
            host="127.0.0.1",
            port=8043,
            password="wspass12345",
            chat_bot=MyBot(),
            logging_enabled=True
        )
        
        client = MccClient(options)
        client.connect()
        
        # Keep running
        while True:
            time.sleep(1)
    """
    
    def __init__(self, options: Options):
        """
        Initialize the MCC client.
        
        Args:
            options: Configuration options.
        """
        self._options = options
        self._state = States.DISCONNECTED
        self._last_disconnect_code = DisconnectCodes.NORMAL
        
        # WebSocket
        self._ws: Optional[websocket.WebSocketApp] = None
        self._ws_thread: Optional[threading.Thread] = None
        
        # Command queue
        self._command_queue = CommandQueue(options.execution_timeout)
        
        # Reconnection
        self._should_reconnect = options.reconnect
        self._reconnect_timeout = options.reconnect_timeout
        self._reconnect_attempts = options.reconnect_attempts
        self._current_reconnect_attempt = 0
        self._was_reconnecting = False
        
        # ChatBot
        self._chat_bot = options.chat_bot
        
        # Ready event
        self._ready_event = threading.Event()
    
    # ========================================================================
    # Public Methods
    # ========================================================================
    
    def connect(self) -> None:
        """Connect to the MCC WebSocket server."""
        self._last_disconnect_code = DisconnectCodes.NORMAL
        
        if self._state == States.CONNECTED:
            self.info("Reconnect requested, dropping the old connection...")
            self.disconnect()
            self.info("Reconnecting...")
        else:
            self.info(f"Connecting to {self._options.host} on port {self._options.port}...")
        
        self._state = States.CONNECTING
        
        # Create WebSocket URL
        ws_url = f"ws://{self._options.host}:{self._options.port}/mcc"
        
        # Create WebSocket
        self._ws = websocket.WebSocketApp(
            ws_url,
            on_open=self._on_open,
            on_message=self._on_message,
            on_close=self._on_close,
            on_error=self._on_error
        )
        
        # Start command queue
        self._command_queue.set_send_callback(self._send_ws_message)
        self._command_queue.start()
        
        # Run WebSocket in a separate thread
        self._ws_thread = threading.Thread(
            target=self._ws.run_forever,
            daemon=True,
            name="MccPy-WebSocket"
        )
        self._ws_thread.start()
    
    def disconnect(self) -> None:
        """Disconnect from the MCC WebSocket server."""
        self._state = States.DISCONNECTED
        self._should_reconnect = False  # Prevent auto-reconnect
        
        # Stop command queue
        self._command_queue.stop()
        
        # Close WebSocket
        if self._ws:
            self._ws.close()
        
        self.info("Disconnected!")
    
    def wait_for_ready(self, timeout: Optional[float] = None) -> bool:
        """
        Wait for the client to be ready (connected and initialized).
        
        Args:
            timeout: Maximum time to wait in seconds.
        
        Returns:
            True if ready, False if timeout occurred.
        """
        return self._ready_event.wait(timeout)
    
    def wait_for_queue_completion(self, timeout: Optional[float] = None) -> bool:
        """
        Wait for all queued commands to complete.
        
        Args:
            timeout: Maximum time to wait in seconds.
        
        Returns:
            True if all commands completed, False if timeout occurred.
        """
        return self._command_queue.wait_for_completion(timeout)
    
    def get_state(self) -> States:
        """Get current connection state."""
        return self._state
    
    def get_command_queue(self) -> CommandQueue:
        """Get the command queue instance."""
        return self._command_queue
    
    def get_last_disconnect_code(self) -> DisconnectCodes:
        """Get the last disconnect code."""
        return self._last_disconnect_code
    
    def get_queue_size(self) -> int:
        """Get the number of commands waiting in the queue."""
        return self._command_queue.get_queue_size()
    
    def is_executing(self) -> bool:
        """Check if a command is currently being executed."""
        return self._command_queue.is_executing()
    
    # ========================================================================
    # Logging Methods
    # ========================================================================
    
    def info(self, message: str) -> None:
        """Log an info message."""
        if self._options.logging_enabled and (self._options.log_levels & LogLevel.INFO):
            self._options.logger.info(message)
    
    def warn(self, message: str) -> None:
        """Log a warning message."""
        if self._options.logging_enabled and (self._options.log_levels & LogLevel.WARN):
            self._options.logger.warn(message)
    
    def error(self, message: str) -> None:
        """Log an error message."""
        if self._options.logging_enabled and (self._options.log_levels & LogLevel.ERROR):
            self._options.logger.error(message)
    
    def debug(self, message: str) -> None:
        """Log a debug message."""
        if self._options.logging_enabled and (self._options.log_levels & LogLevel.DEBUG):
            self._options.logger.debug(message)
    
    # ========================================================================
    # WebSocket Callbacks
    # ========================================================================
    
    def _send_ws_message(self, message: str) -> None:
        """Send a message via WebSocket."""
        if self._ws:
            self._ws.send(message)
    
    def _on_open(self, ws) -> None:
        """Called when WebSocket connection is opened."""
        self._was_reconnecting = False
        self._state = States.CONNECTED
        self.info(f"Successfully connected to {self._options.host} on port {self._options.port}!")
        
        self._chat_bot.set_client(self)
        self._current_reconnect_attempt = 0
        
        # Authenticate if password is provided
        if self._options.password:
            cmd = AuthenticateCommand(self._options.password)
            self._ws.send(cmd.to_json())
        
        # Set session ID if provided
        if self._options.session_name:
            cmd = ChangeSessionIdCommand(self._options.session_name)
            self._ws.send(cmd.to_json())
        
        # Call bot's initialize callback
        self._chat_bot.on_initialize()
        
        # Signal ready
        self._ready_event.set()
    
    def _on_message(self, ws, message: str) -> None:
        """Called when a WebSocket message is received."""
        if not message:
            return
        
        try:
            parsed = json.loads(message)
            data = json.loads(parsed.get('data', '{}'))
            event = parsed.get('event', '')
            self._handle_event(event, data)
        except json.JSONDecodeError as e:
            self.error(f"Error parsing message: {message} > {e}")
            if hasattr(self._chat_bot, 'on_event_error'):
                self._chat_bot.on_event_error(message, str(e))
        except Exception as e:
            self.error(f"Error processing message: {e}")
            if hasattr(self._chat_bot, 'on_event_error'):
                self._chat_bot.on_event_error(message, str(e))
    
    def _on_close(self, ws, close_status_code, close_msg) -> None:
        """Called when WebSocket connection is closed."""
        self._state = States.DISCONNECTED
        self._ready_event.clear()
        
        # Call bot's destroy callback
        if hasattr(self._chat_bot, 'on_destroy'):
            self._chat_bot.on_destroy()
        
        if close_status_code:
            self.warn(f"Connection closed: {close_status_code} - {close_msg}")
        else:
            self.info("Connection closed cleanly!")
        
        # Handle reconnection
        if (self._last_disconnect_code != DisconnectCodes.INVALID_PASSWORD and 
            self._should_reconnect):
            if self._current_reconnect_attempt < self._reconnect_attempts:
                self._current_reconnect_attempt += 1
                
                if self._was_reconnecting:
                    remaining = self._reconnect_attempts - self._current_reconnect_attempt + 1
                    self.info(f"Failed to reconnect, attempting {remaining} times more!")
                
                self.info(f"Reconnecting in {self._reconnect_timeout} seconds...")
                self._was_reconnecting = True
                
                # Schedule reconnection
                timer = threading.Timer(self._reconnect_timeout, self.connect)
                timer.daemon = True
                timer.start()
            else:
                self.info("Maximum reconnect attempts reached. Abandoning reconnection.")
    
    def _on_error(self, ws, error) -> None:
        """Called when a WebSocket error occurs."""
        self._state = States.ERROR
        self.error(f"WebSocket error: {error}")
    
    # ========================================================================
    # Event Handling
    # ========================================================================
    
    def _handle_event(self, event: str, data: Dict[str, Any]) -> None:
        """Handle an incoming event."""
        if not event or not event.strip():
            return
        
        self.debug(f"Got event (\"{event}\"): {json.dumps(data)[:200]}...")
        
        # Handle command response
        if event == 'OnWsCommandResponse':
            self._handle_command_response(data)
            return
        
        # Dispatch to ChatBot
        self._dispatch_event(event, data)
    
    def _handle_command_response(self, data: Dict[str, Any]) -> None:
        """Handle a command response."""
        if data.get('error'):
            self.error(f"Command error: {data.get('message', 'Unknown error')}")
            return
        
        request_id = data.get('requestId', '')
        result = data.get('result')
        success = data.get('success', True)
        
        if not success:
            message = result or data.get('message', 'Command failed')
            
            # Check for password error
            if isinstance(message, str) and 'password' in message.lower():
                if 'valid' in message.lower() or 'incorrect' in message.lower():
                    self.error(message)
                    self._last_disconnect_code = DisconnectCodes.INVALID_PASSWORD
                    self.disconnect()
                    return
            
            self.error(f"Command failed: {message}")
            self._command_queue.complete_command(request_id, result, False, str(message))
        else:
            self._command_queue.complete_command(request_id, result, True)
    
    def _dispatch_event(self, event: str, data: Dict[str, Any]) -> None:
        """Dispatch an event to the ChatBot."""
        try:
            # Map event names to handler methods
            event_handlers = {
                "OnGameJoined": lambda: self._chat_bot.on_game_joined(),
                "OnBlockBreakAnimation": lambda: self._chat_bot.on_block_break_animation(
                    Entity.from_dict(data.get('entity', {})),
                    Location.from_dict(data.get('location', {})),
                    data.get('stage', 0)
                ),
                "OnEntityAnimation": lambda: self._chat_bot.on_entity_animation(
                    Entity.from_dict(data.get('entity', {})),
                    data.get('animation', 0)
                ),
                "OnChatPrivate": lambda: self._chat_bot.on_chat_private(
                    data.get('sender', ''),
                    data.get('message', ''),
                    data.get('rawText', '')
                ),
                "OnChatPublic": lambda: self._chat_bot.on_chat_public(
                    data.get('username', ''),
                    data.get('message', ''),
                    data.get('rawText', '')
                ),
                "OnTeleportRequest": lambda: self._chat_bot.on_teleport_request(
                    data.get('sender', ''),
                    data.get('rawText', '')
                ),
                "OnChatRaw": lambda: self._chat_bot.on_chat_raw(
                    data.get('text', ''),
                    data.get('json')
                ),
                "OnDisconnect": lambda: self._chat_bot.on_disconnect(
                    data.get('reason', ''),
                    data.get('message', '')
                ),
                "OnPlayerProperty": lambda: self._chat_bot.on_player_property(data),
                "OnServerTpsUpdate": lambda: self._chat_bot.on_server_tps_update(
                    data.get('tps', 20.0)
                ),
                "OnTimeUpdate": lambda: self._chat_bot.on_time_update(
                    data.get('worldAge', 0),
                    data.get('timeOfDay', 0)
                ),
                "OnEntityMove": lambda: self._chat_bot.on_entity_move(
                    Entity.from_dict(data)
                ),
                "OnInternalCommand": lambda: self._chat_bot.on_internal_command(
                    data.get('command', ''),
                    data.get('parameters', ''),
                    data.get('result', '')
                ),
                "OnEntitySpawn": lambda: self._chat_bot.on_entity_spawn(
                    Entity.from_dict(data)
                ),
                "OnEntityDespawn": lambda: self._chat_bot.on_entity_despawn(
                    Entity.from_dict(data)
                ),
                "OnHeldItemChange": lambda: self._chat_bot.on_held_item_change(
                    data.get('itemSlot', 0)
                ),
                "OnHealthUpdate": lambda: self._chat_bot.on_health_update(
                    data.get('health', 0.0),
                    data.get('food', 0)
                ),
                "OnExplosion": lambda: self._chat_bot.on_explosion(
                    Location.from_dict(data.get('location', {})),
                    data.get('strength', 0.0),
                    data.get('recordCount', 0)
                ),
                "OnSetExperience": lambda: self._chat_bot.on_set_experience(
                    data.get('experienceBar', 0.0),
                    data.get('level', 0),
                    data.get('totalExperience', 0)
                ),
                "OnGamemodeUpdate": lambda: self._chat_bot.on_gamemode_update(
                    data.get('playerName', ''),
                    data.get('uuid', ''),
                    data.get('gameMode', '')
                ),
                "OnLatencyUpdate": lambda: self._chat_bot.on_latency_update(
                    data.get('playerName', ''),
                    data.get('uuid', ''),
                    data.get('latency', 0)
                ),
                "OnMapData": lambda: self._chat_bot.on_map_data(
                    data.get('mapId', 0),
                    data.get('scale', 0),
                    data.get('trackingPosition', False),
                    data.get('locked', False),
                    [MapIcon.from_dict(i) for i in data.get('icons', [])],
                    data.get('columnsUpdated', 0),
                    data.get('rowsUpdated', 0),
                    data.get('mapColumnX', data.get('mapCoulmnX', 0)),
                    data.get('mapRowZ', 0),
                    data.get('colors', [])
                ),
                "OnTradeList": lambda: self._chat_bot.on_trade_list(
                    data.get('windowId', 0),
                    data.get('trades'),
                    data.get('villagerInfo')
                ),
                "OnTitle": lambda: self._chat_bot.on_title(
                    data.get('action', ''),
                    data.get('titleText', ''),
                    data.get('subtitleText', ''),
                    data.get('actionBarText', ''),
                    data.get('fadeIn', 0),
                    data.get('stay', 0),
                    data.get('rawJson')
                ),
                "OnEntityEquipment": lambda: self._chat_bot.on_entity_equipment(
                    Entity.from_dict(data.get('entity', {})),
                    data.get('slot', 0),
                    Item.from_dict(data.get('item'))
                ),
                "OnEntityEffect": lambda: self._chat_bot.on_entity_effect(
                    Entity.from_dict(data.get('entity', {})),
                    data.get('effect', ''),
                    data.get('amplifier', 0),
                    data.get('duration', 0),
                    data.get('flags', 0)
                ),
                "OnScoreboardObjective": lambda: self._chat_bot.on_scoreboard_objective(
                    data.get('objectiveName', ''),
                    data.get('mode', 0),
                    data.get('objectiveValue', ''),
                    data.get('type', 0),
                    data.get('rawJson')
                ),
                "OnUpdateScore": lambda: self._chat_bot.on_update_score(
                    data.get('entityName', ''),
                    data.get('action', 0),
                    data.get('objectiveName', ''),
                    data.get('type', 0)
                ),
                "OnInventoryUpdate": lambda: self._chat_bot.on_inventory_update(
                    data.get('inventoryId', 0)
                ),
                "OnInventoryOpen": lambda: self._chat_bot.on_inventory_open(
                    data.get('inventoryId', 0)
                ),
                "OnInventoryClose": lambda: self._chat_bot.on_inventory_close(
                    data.get('inventoryId', 0)
                ),
                "OnPlayerJoin": lambda: self._chat_bot.on_player_join(
                    data.get('uuid', ''),
                    data.get('name', '')
                ),
                "OnPlayerLeave": lambda: self._chat_bot.on_player_leave(
                    data.get('uuid', ''),
                    data.get('name', '')
                ),
                "OnDeath": lambda: self._chat_bot.on_death(),
                "OnRespawn": lambda: self._chat_bot.on_respawn(),
                "OnEntityHealth": lambda: self._chat_bot.on_entity_health(
                    Entity.from_dict(data.get('entity', {})),
                    data.get('health', 0.0)
                ),
                "OnEntityMetadata": lambda: self._chat_bot.on_entity_metadata(
                    Entity.from_dict(data.get('entity', {})),
                    data.get('metadata', {})
                ),
                "OnPlayerStatus": lambda: self._chat_bot.on_player_status(
                    data.get('statusId', 0)
                ),
                "OnNetworkPacket": lambda: self._chat_bot.on_network_packet(
                    data.get('packetId', 0),
                    data.get('isLogin', False),
                    data.get('isInbound', True),
                    data.get('packetData')
                ),
            }
            
            handler = event_handlers.get(event)
            if handler:
                handler()
            else:
                # Unhandled event
                if hasattr(self._chat_bot, 'on_unhandled_event'):
                    self._chat_bot.on_unhandled_event(event, data)
        
        except Exception as e:
            self.error(f"Error dispatching event {event}: {e}")
            if hasattr(self._chat_bot, 'on_event_error'):
                self._chat_bot.on_event_error(event, str(e))
