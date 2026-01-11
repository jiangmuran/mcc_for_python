# -*- coding: utf-8 -*-
"""
Location type definition for MccPy.
"""

from dataclasses import dataclass
from typing import Optional, Any, Dict


@dataclass
class Location:
    """
    Represents a location in the Minecraft world.
    
    Attributes:
        x: X coordinate
        y: Y coordinate
        z: Z coordinate
    """
    x: float
    y: float
    z: float
    
    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'Location':
        """Create a Location from a dictionary."""
        return cls(
            x=float(data.get('X', data.get('x', 0))),
            y=float(data.get('Y', data.get('y', 0))),
            z=float(data.get('Z', data.get('z', 0)))
        )
    
    def to_dict(self) -> Dict[str, float]:
        """Convert to dictionary."""
        return {'x': self.x, 'y': self.y, 'z': self.z}
    
    def distance_to(self, other: 'Location') -> float:
        """Calculate distance to another location."""
        import math
        return math.sqrt(
            (self.x - other.x) ** 2 +
            (self.y - other.y) ** 2 +
            (self.z - other.z) ** 2
        )
    
    def __str__(self) -> str:
        return f"Location(x={self.x:.2f}, y={self.y:.2f}, z={self.z:.2f})"
