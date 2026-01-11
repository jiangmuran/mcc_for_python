# -*- coding: utf-8 -*-
"""
Connection states for MccPy client.
"""

from enum import IntEnum


class States(IntEnum):
    """Connection state enumeration."""
    DISCONNECTED = 0
    CONNECTED = 1
    CONNECTING = 2
    ERROR = 3
