# -*- coding: utf-8 -*-
"""
Base command class for MccPy commands.
"""

import json
import random
import string
from typing import Any, List


class Command:
    """
    Base class for all MCC commands.
    
    Each command has a name, request ID, and parameters.
    The command can be serialized to JSON for sending via WebSocket.
    """
    
    def __init__(self, name: str):
        """
        Initialize a command.
        
        Args:
            name: The command name (e.g., "GetCurrentLocation").
        """
        self._name = name
        self._request_id = self._generate_request_id()
    
    @staticmethod
    def _generate_request_id(length: int = 20) -> str:
        """Generate a random request ID."""
        chars = string.ascii_letters + string.digits
        return ''.join(random.choice(chars) for _ in range(length))
    
    def get_request_id(self) -> str:
        """Get the request ID for this command."""
        return self._request_id
    
    def get_name(self) -> str:
        """Get the command name."""
        return self._name
    
    def get_parameters(self) -> List[Any]:
        """
        Get command parameters.
        
        Override this method in subclasses to provide command-specific parameters.
        
        Returns:
            List of parameter values.
        """
        return []
    
    def to_json(self) -> str:
        """
        Serialize the command to JSON string.
        
        Returns:
            JSON string representation of the command.
        """
        return json.dumps({
            "command": self._name,
            "requestId": self._request_id,
            "parameters": self.get_parameters()
        })


# Protocol Commands

class AuthenticateCommand(Command):
    """Authenticate with the MCC WebSocket server."""
    
    def __init__(self, password: str):
        super().__init__("Authenticate")
        self.password = password
    
    def get_parameters(self) -> List[Any]:
        return [self.password]


class ChangeSessionIdCommand(Command):
    """Change the session ID/name."""
    
    def __init__(self, session_name: str):
        super().__init__("ChangeSessionId")
        self.session_name = session_name
    
    def get_parameters(self) -> List[Any]:
        return [self.session_name]


# Logging Commands

class LogToConsoleCommand(Command):
    """Log a message to MCC console."""
    
    def __init__(self, message: str):
        super().__init__("LogToConsole")
        self.message = message
    
    def get_parameters(self) -> List[Any]:
        return [self.message]


class LogDebugToConsoleCommand(Command):
    """Log a debug message to MCC console."""
    
    def __init__(self, message: str):
        super().__init__("LogDebugToConsole")
        self.message = message
    
    def get_parameters(self) -> List[Any]:
        return [self.message]


class LogToConsoleTranslatedCommand(Command):
    """Log a translated message to MCC console."""
    
    def __init__(self, message: str):
        super().__init__("LogToConsoleTranslated")
        self.message = message
    
    def get_parameters(self) -> List[Any]:
        return [self.message]


class LogDebugToConsoleTranslatedCommand(Command):
    """Log a translated debug message to MCC console."""
    
    def __init__(self, message: str):
        super().__init__("LogDebugToConsoleTranslated")
        self.message = message
    
    def get_parameters(self) -> List[Any]:
        return [self.message]


# Connection Commands

class ReconnectToTheServerCommand(Command):
    """Reconnect to the Minecraft server."""
    
    def __init__(self, extra_attempts: int = -1, delay_seconds: int = 5):
        super().__init__("ReconnectToTheServer")
        self.extra_attempts = extra_attempts
        self.delay_seconds = delay_seconds
    
    def get_parameters(self) -> List[Any]:
        return [self.extra_attempts, self.delay_seconds]


class DisconnectAndExitCommand(Command):
    """Disconnect from server and exit MCC."""
    
    def __init__(self):
        super().__init__("DisconnectAndExit")


class RunScriptCommand(Command):
    """Run a MCC C# script."""
    
    def __init__(self, script_name: str):
        super().__init__("RunScript")
        self.script_name = script_name
    
    def get_parameters(self) -> List[Any]:
        return [self.script_name]


# Terrain Commands

class GetTerrainEnabledCommand(Command):
    """Check if terrain handling is enabled."""
    
    def __init__(self):
        super().__init__("GetTerrainEnabled")


class SetTerrainEnabledCommand(Command):
    """Enable or disable terrain handling."""
    
    def __init__(self, enabled: bool):
        super().__init__("SetTerrainEnabled")
        self.enabled = enabled
    
    def get_parameters(self) -> List[Any]:
        return [self.enabled]


class GetEntityHandlingEnabledCommand(Command):
    """Check if entity handling is enabled."""
    
    def __init__(self):
        super().__init__("GetEntityHandlingEnabled")


# Movement Commands

class SneakCommand(Command):
    """Toggle sneak."""
    
    def __init__(self, toggle: bool):
        super().__init__("Sneak")
        self.toggle = toggle
    
    def get_parameters(self) -> List[Any]:
        return [self.toggle]


class SendEntityActionCommand(Command):
    """Send an entity action."""
    
    def __init__(self, action_type: int):
        super().__init__("SendEntityAction")
        self.action_type = action_type
    
    def get_parameters(self) -> List[Any]:
        return [self.action_type]


class GetCurrentLocationCommand(Command):
    """Get current bot location."""
    
    def __init__(self):
        super().__init__("GetCurrentLocation")


class MoveToLocationCommand(Command):
    """Move to a location in the world."""
    
    def __init__(self, x: float, y: float, z: float,
                 allow_unsafe: bool = False,
                 allow_direct_teleport: bool = False,
                 max_offset: int = 0,
                 min_offset: int = 0):
        super().__init__("MoveToLocation")
        self.x = x
        self.y = y
        self.z = z
        self.allow_unsafe = allow_unsafe
        self.allow_direct_teleport = allow_direct_teleport
        self.max_offset = max_offset
        self.min_offset = min_offset
    
    def get_parameters(self) -> List[Any]:
        return [self.x, self.y, self.z, self.allow_unsafe, 
                self.allow_direct_teleport, self.max_offset, self.min_offset]


class ClientIsMovingCommand(Command):
    """Check if the bot is currently moving."""
    
    def __init__(self):
        super().__init__("ClientIsMoving")


class LookAtLocationCommand(Command):
    """Make the bot look at a specific location."""
    
    def __init__(self, x: float, y: float, z: float):
        super().__init__("LookAtLocation")
        self.x = x
        self.y = y
        self.z = z
    
    def get_parameters(self) -> List[Any]:
        return [self.x, self.y, self.z]


# Block Commands

class DigBlockCommand(Command):
    """Dig a block at the specified location."""
    
    def __init__(self, x: float, y: float, z: float,
                 swing_arms: bool = True, look_at_block: bool = True):
        super().__init__("DigBlock")
        self.x = x
        self.y = y
        self.z = z
        self.swing_arms = swing_arms
        self.look_at_block = look_at_block
    
    def get_parameters(self) -> List[Any]:
        return [self.x, self.y, self.z, self.swing_arms, self.look_at_block]


class SendPlaceBlockCommand(Command):
    """Place a block at the specified location."""
    
    def __init__(self, x: float, y: float, z: float,
                 direction: int, hand: int = 0):
        super().__init__("SendPlaceBlock")
        self.x = x
        self.y = y
        self.z = z
        self.direction = direction
        self.hand = hand
    
    def get_parameters(self) -> List[Any]:
        return [self.x, self.y, self.z, self.direction, self.hand]


# World Commands

class GetWorldCommand(Command):
    """Get world information."""
    
    def __init__(self):
        super().__init__("GetWorld")


class GetTimestampCommand(Command):
    """Get current timestamp."""
    
    def __init__(self):
        super().__init__("GetTimestamp")


# Entity Commands

class GetEntitiesCommand(Command):
    """Get entities around the player."""
    
    def __init__(self):
        super().__init__("GetEntities")


class InteractEntityCommand(Command):
    """Interact with an entity."""
    
    def __init__(self, entity_id: int, interaction_type: int, hand: int = 0):
        super().__init__("InteractEntity")
        self.entity_id = entity_id
        self.interaction_type = interaction_type
        self.hand = hand
    
    def get_parameters(self) -> List[Any]:
        return [self.entity_id, self.interaction_type, self.hand]


class SendAnimationCommand(Command):
    """Send an animation (e.g., hand swing)."""
    
    def __init__(self, hand: int = 0):
        super().__init__("SendAnimation")
        self.hand = hand
    
    def get_parameters(self) -> List[Any]:
        return [self.hand]


# Player Info Commands

class GetUsernameCommand(Command):
    """Get current username."""
    
    def __init__(self):
        super().__init__("GetUsername")


class GetUserUUIDCommand(Command):
    """Get current user UUID."""
    
    def __init__(self):
        super().__init__("GetUserUUID")


class GetGamemodeCommand(Command):
    """Get current game mode."""
    
    def __init__(self):
        super().__init__("GetGamemode")


class GetYawCommand(Command):
    """Get current yaw angle."""
    
    def __init__(self):
        super().__init__("GetYaw")


class GetPitchCommand(Command):
    """Get current pitch angle."""
    
    def __init__(self):
        super().__init__("GetPitch")


class GetOnlinePlayersCommand(Command):
    """Get list of online players."""
    
    def __init__(self):
        super().__init__("GetOnlinePlayers")


class GetOnlinePlayersWithUUIDCommand(Command):
    """Get list of online players with their UUIDs."""
    
    def __init__(self):
        super().__init__("GetOnlinePlayersWithUUID")


class GetPlayersLatencyCommand(Command):
    """Get players' latency information."""
    
    def __init__(self):
        super().__init__("GetPlayersLatency")


# Server Info Commands

class GetServerHostCommand(Command):
    """Get server host address."""
    
    def __init__(self):
        super().__init__("GetServerHost")


class GetServerPortCommand(Command):
    """Get server port."""
    
    def __init__(self):
        super().__init__("GetServerPort")


class GetServerTPSCommand(Command):
    """Get server TPS."""
    
    def __init__(self):
        super().__init__("GetServerTPS")


class GetProtocolVersionCommand(Command):
    """Get protocol version."""
    
    def __init__(self):
        super().__init__("GetProtocolVersion")


class GetMaxChatMessageLengthCommand(Command):
    """Get maximum chat message length."""
    
    def __init__(self):
        super().__init__("GetMaxChatMessageLength")


# Inventory Commands

class GetInventoryEnabledCommand(Command):
    """Check if inventory handling is enabled."""
    
    def __init__(self):
        super().__init__("GetInventoryEnabled")


class GetPlayerInventoryCommand(Command):
    """Get player inventory."""
    
    def __init__(self):
        super().__init__("GetPlayerInventory")


class GetInventoriesCommand(Command):
    """Get all open inventories."""
    
    def __init__(self):
        super().__init__("GetInventories")


class SetSlotCommand(Command):
    """Set active hotbar slot."""
    
    def __init__(self, slot_id: int):
        super().__init__("SetSlot")
        self.slot_id = slot_id
    
    def get_parameters(self) -> List[Any]:
        return [self.slot_id]


class GetCurrentSlotCommand(Command):
    """Get current active hotbar slot."""
    
    def __init__(self):
        super().__init__("GetCurrentSlot")


class ChangeSlotCommand(Command):
    """Change active hotbar slot."""
    
    def __init__(self, slot_id: int):
        super().__init__("ChangeSlot")
        self.slot_id = slot_id
    
    def get_parameters(self) -> List[Any]:
        return [self.slot_id]


class WindowActionCommand(Command):
    """Perform inventory window action."""
    
    def __init__(self, window_id: int, slot_id: int, action_type: int):
        super().__init__("WindowAction")
        self.window_id = window_id
        self.slot_id = slot_id
        self.action_type = action_type
    
    def get_parameters(self) -> List[Any]:
        return [self.window_id, self.slot_id, self.action_type]


class ClearInventoriesCommand(Command):
    """Clear inventory list."""
    
    def __init__(self):
        super().__init__("ClearInventories")


class CloseInventoryCommand(Command):
    """Close an inventory."""
    
    def __init__(self, window_id: int):
        super().__init__("CloseInventory")
        self.window_id = window_id
    
    def get_parameters(self) -> List[Any]:
        return [self.window_id]


class UseItemInHandCommand(Command):
    """Use item in hand."""
    
    def __init__(self):
        super().__init__("UseItemInHand")


# Creative Mode Commands

class CreativeGiveCommand(Command):
    """Give item in creative mode."""
    
    def __init__(self, slot: int, item_type: int, count: int, nbt: str = None):
        super().__init__("CreativeGive")
        self.slot = slot
        self.item_type = item_type
        self.count = count
        self.nbt = nbt
    
    def get_parameters(self) -> List[Any]:
        params = [self.slot, self.item_type, self.count]
        if self.nbt:
            params.append(self.nbt)
        return params


class CreativeDeleteCommand(Command):
    """Delete item in creative mode."""
    
    def __init__(self, slot: int):
        super().__init__("CreativeDelete")
        self.slot = slot
    
    def get_parameters(self) -> List[Any]:
        return [self.slot]


# Other Commands

class RespawnCommand(Command):
    """Respawn the bot."""
    
    def __init__(self):
        super().__init__("Respawn")


class UpdateSignCommand(Command):
    """Update a sign's text."""
    
    def __init__(self, x: float, y: float, z: float,
                 line1: str, line2: str, line3: str, line4: str):
        super().__init__("UpdateSign")
        self.x = x
        self.y = y
        self.z = z
        self.line1 = line1
        self.line2 = line2
        self.line3 = line3
        self.line4 = line4
    
    def get_parameters(self) -> List[Any]:
        return [self.x, self.y, self.z, self.line1, self.line2, self.line3, self.line4]


class SelectTradeCommand(Command):
    """Select a villager trade."""
    
    def __init__(self, selected_slot: int):
        super().__init__("SelectTrade")
        self.selected_slot = selected_slot
    
    def get_parameters(self) -> List[Any]:
        return [self.selected_slot]


class UpdateCommandBlockCommand(Command):
    """Update a command block."""
    
    def __init__(self, x: float, y: float, z: float,
                 command: str, mode: int, flags: int):
        super().__init__("UpdateCommandBlock")
        self.x = x
        self.y = y
        self.z = z
        self.command = command
        self.mode = mode
        self.flags = flags
    
    def get_parameters(self) -> List[Any]:
        return [self.x, self.y, self.z, self.command, self.mode, self.flags]
