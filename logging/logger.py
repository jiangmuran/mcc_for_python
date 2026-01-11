# -*- coding: utf-8 -*-
"""
Logger interface for MccPy.
"""

from abc import ABC, abstractmethod
from typing import Optional


class Logger(ABC):
    """Abstract base class for loggers."""
    
    @abstractmethod
    def info(self, message: str) -> None:
        """Log an info message."""
        pass
    
    @abstractmethod
    def warn(self, message: str) -> None:
        """Log a warning message."""
        pass
    
    @abstractmethod
    def error(self, message: str) -> None:
        """Log an error message."""
        pass
    
    @abstractmethod
    def debug(self, message: str) -> None:
        """Log a debug message."""
        pass
