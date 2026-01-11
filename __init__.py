# -*- coding: utf-8 -*-
"""
MccPy - Python client library for Minecraft Console Client (MCC)

This library provides a Python interface to interact with MCC via WebSocket.

Example:
    from mccpy import MccClient, ChatBot, Options, LogLevel
    
    class MyBot(ChatBot):
        def on_game_joined(self):
            print("Game joined!")
            location = self.get_current_location()
            print(f"Location: {location}")
        
        def on_chat_public(self, username, message, raw_text):
            print(f"{username}: {message}")
    
    options = Options(
        host="127.0.0.1",
        port=8043,
        password="wspass12345",
        chat_bot=MyBot(),
        logging_enabled=True
    )
    
    client = MccClient(options)
    client.connect()
"""

__version__ = "1.0.0"
__author__ = "MCC Team"

# Core classes
from .client import MccClient
from .chatbot import ChatBot
from .options import Options
from .states import States
from .disconnect_codes import DisconnectCodes
from .command_queue import CommandQueue

# Logging
from .logging import Logger, ConsoleLogger, LogLevel

# Types
from .types import (
    Location,
    Entity,
    MapIcon,
    Item,
    Container,
    VillagerTrade,
    Direction,
    Hand,
    InteractType,
    EntityActionType,
    WindowActionType,
    CommandBlockMode,
    CommandBlockFlags,
    EntityType,
    EntityPose,
    MapIconType
)

# Commands
from .commands import Command

__all__ = [
    # Version
    '__version__',
    '__author__',
    
    # Core
    'MccClient',
    'ChatBot',
    'Options',
    'States',
    'DisconnectCodes',
    'CommandQueue',
    
    # Logging
    'Logger',
    'ConsoleLogger',
    'LogLevel',
    
    # Types
    'Location',
    'Entity',
    'MapIcon',
    'Item',
    'Container',
    'VillagerTrade',
    
    # Enums
    'Direction',
    'Hand',
    'InteractType',
    'EntityActionType',
    'WindowActionType',
    'CommandBlockMode',
    'CommandBlockFlags',
    'EntityType',
    'EntityPose',
    'MapIconType',
    
    # Commands
    'Command',
]
