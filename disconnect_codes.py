# -*- coding: utf-8 -*-
"""
Disconnect codes for MccPy client.
"""

from enum import IntEnum


class DisconnectCodes(IntEnum):
    """Disconnect code enumeration."""
    NORMAL = 0
    INVALID_PASSWORD = 1
    FATAL_ERROR = 2
