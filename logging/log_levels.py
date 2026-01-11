# -*- coding: utf-8 -*-
"""
Log levels for MccPy logging system.
"""

from enum import IntFlag


class LogLevel(IntFlag):
    """Log level flags (can be combined with |)."""
    NONE = 0
    INFO = 1 << 0    # 1
    WARN = 1 << 1    # 2
    ERROR = 1 << 2   # 4
    DEBUG = 1 << 3   # 8
    ALL = INFO | WARN | ERROR | DEBUG
