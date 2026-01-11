# -*- coding: utf-8 -*-
"""
Configuration options for MccPy client.
"""

from dataclasses import dataclass, field
from typing import Optional, TYPE_CHECKING

from .logging.logger import Logger
from .logging.console_logger import ConsoleLogger
from .logging.log_levels import LogLevel

if TYPE_CHECKING:
    from .chatbot import ChatBot


@dataclass
class Options:
    """
    Configuration options for the MCC client.
    
    Attributes:
        host: WebSocket server host address.
        port: WebSocket server port.
        password: Optional password for authentication.
        session_name: Optional session name/ID.
        chat_bot: ChatBot instance for handling events and commands.
        logging_enabled: Whether logging is enabled.
        log_levels: Log level flags (can be combined with |).
        logger: Logger instance for logging.
        execution_timeout: Command execution timeout in seconds.
        reconnect: Whether to automatically reconnect on disconnect.
        reconnect_timeout: Delay between reconnection attempts in seconds.
        reconnect_attempts: Maximum number of reconnection attempts.
    """
    host: str
    port: int
    chat_bot: 'ChatBot'
    password: Optional[str] = None
    session_name: Optional[str] = None
    logging_enabled: bool = True
    log_levels: LogLevel = LogLevel.INFO | LogLevel.WARN | LogLevel.ERROR
    logger: Optional[Logger] = None
    execution_timeout: float = 5.0
    reconnect: bool = False
    reconnect_timeout: float = 30.0
    reconnect_attempts: int = 10
    
    def __post_init__(self):
        """Validate options after initialization."""
        if not self.host or not self.host.strip():
            raise ValueError("Please provide a valid non-empty host!")
        
        if self.port < 0 or self.port > 65535:
            raise ValueError("Please provide a valid port! [0-65535]")
        
        if self.session_name is not None:
            if not self.session_name.strip() or len(self.session_name) > 32:
                raise ValueError(
                    "Please provide a valid session name "
                    "(1-32 characters)!"
                )
        
        if self.password is not None and not self.password.strip():
            raise ValueError("Please provide a valid password!")
        
        if self.chat_bot is None:
            raise ValueError("Please provide a valid ChatBot instance!")
        
        # Set default logger if not provided
        if self.logger is None:
            self.logger = ConsoleLogger()
