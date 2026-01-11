# -*- coding: utf-8 -*-
"""
Entity type definition for MccPy.
"""

from dataclasses import dataclass, field
from typing import Optional, Any, Dict, List
from .location import Location
from .enums import EntityType, EntityPose


@dataclass
class Entity:
    """
    Represents an entity in the Minecraft world.
    
    Attributes:
        id: Entity ID
        uuid: Entity UUID
        name: Entity name (for players)
        custom_name: Custom name if set
        custom_name_json: Custom name as JSON
        is_custom_name_visible: Whether custom name is visible
        latency: Entity latency (for players)
        type: Entity type
        location: Entity location
        yaw: Entity yaw angle
        pitch: Entity pitch angle
        object_data: Object data
        health: Entity health
        pose: Entity pose
        metadata: Entity metadata
        equipment: Entity equipment
    """
    id: int
    uuid: str
    type: int
    location: Location
    name: Optional[str] = None
    custom_name: Optional[str] = None
    custom_name_json: Optional[str] = None
    is_custom_name_visible: bool = False
    latency: int = 0
    yaw: float = 0.0
    pitch: float = 0.0
    object_data: int = 0
    health: float = 0.0
    pose: int = 0
    metadata: Optional[Dict[str, Any]] = None
    equipment: Optional[Dict[str, Any]] = None
    item: Optional[Any] = None
    
    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'Entity':
        """Create an Entity from a dictionary."""
        location_data = data.get('Location', data.get('location', {}))
        if isinstance(location_data, dict):
            location = Location.from_dict(location_data)
        else:
            location = Location(0, 0, 0)
        
        return cls(
            id=data.get('ID', data.get('id', 0)),
            uuid=data.get('UUID', data.get('uuid', '')),
            name=data.get('Name', data.get('name')),
            custom_name=data.get('CustomName', data.get('customName')),
            custom_name_json=data.get('CustomNameJson', data.get('customNameJson')),
            is_custom_name_visible=data.get('IsCustomNameVisible', data.get('isCustomNameVisible', False)),
            latency=data.get('Latency', data.get('latency', 0)),
            type=data.get('Type', data.get('type', 0)),
            location=location,
            yaw=data.get('Yaw', data.get('yaw', 0.0)),
            pitch=data.get('Pitch', data.get('pitch', 0.0)),
            object_data=data.get('ObjectData', data.get('objectData', 0)),
            health=data.get('Health', data.get('health', 0.0)),
            pose=data.get('Pose', data.get('pose', 0)),
            metadata=data.get('Metadata', data.get('metadata')),
            equipment=data.get('Equipment', data.get('equipment')),
            item=data.get('Item', data.get('item'))
        )
    
    def __str__(self) -> str:
        name_str = f" ({self.name})" if self.name else ""
        return f"Entity(id={self.id}, type={self.type}{name_str}, location={self.location})"


@dataclass
class MapIcon:
    """Represents an icon on a map."""
    type: int
    x: int
    z: int
    direction: int
    display_name: Optional[str] = None
    
    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'MapIcon':
        """Create a MapIcon from a dictionary."""
        return cls(
            type=data.get('Type', data.get('type', 0)),
            x=data.get('X', data.get('x', 0)),
            z=data.get('Z', data.get('z', 0)),
            direction=data.get('Direction', data.get('direction', 0)),
            display_name=data.get('DisplayName', data.get('displayName'))
        )
