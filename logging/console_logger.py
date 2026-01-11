# -*- coding: utf-8 -*-
"""
Console logger implementation for MccPy.
"""

import datetime
from .logger import Logger


class ConsoleLogger(Logger):
    """Console logger that prints to stdout."""
    
    def __init__(self, show_timestamp: bool = True):
        """
        Initialize console logger.
        
        Args:
            show_timestamp: Whether to show timestamp in log messages.
        """
        self.show_timestamp = show_timestamp
    
    def _format_message(self, level: str, message: str) -> str:
        """Format log message with optional timestamp."""
        if self.show_timestamp:
            timestamp = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            return f"[{timestamp}] [{level}] {message}"
        return f"[{level}] {message}"
    
    def info(self, message: str) -> None:
        """Log an info message."""
        print(self._format_message("INFO", message))
    
    def warn(self, message: str) -> None:
        """Log a warning message."""
        print(self._format_message("WARN", message))
    
    def error(self, message: str) -> None:
        """Log an error message."""
        print(self._format_message("ERROR", message))
    
    def debug(self, message: str) -> None:
        """Log a debug message."""
        print(self._format_message("DEBUG", message))
