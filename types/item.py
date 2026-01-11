# -*- coding: utf-8 -*-
"""
Item type definition for MccPy.
"""

from dataclasses import dataclass
from typing import Optional, Any, Dict, List


@dataclass
class Item:
    """
    Represents an item in Minecraft.
    
    Attributes:
        type: Item type ID
        count: Item count
        nbt: NBT data
        is_empty: Whether the item slot is empty
        display_name: Display name
        lores: Item lore lines
        damage: Item damage value
    """
    type: int
    count: int = 0
    nbt: Optional[Dict[str, Any]] = None
    is_empty: bool = True
    display_name: Optional[str] = None
    lores: Optional[List[str]] = None
    damage: int = 0
    
    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'Item':
        """Create an Item from a dictionary."""
        if data is None:
            return cls(type=0, is_empty=True)
        
        return cls(
            type=data.get('Type', data.get('type', 0)),
            count=data.get('Count', data.get('count', 0)),
            nbt=data.get('NBT', data.get('nbt')),
            is_empty=data.get('IsEmpty', data.get('isEmpty', True)),
            display_name=data.get('DisplayName', data.get('displayName')),
            lores=data.get('Lores', data.get('lores')),
            damage=data.get('Damage', data.get('damage', 0))
        )
    
    def __str__(self) -> str:
        if self.is_empty:
            return "Item(empty)"
        name = self.display_name or f"type={self.type}"
        return f"Item({name}, count={self.count})"


@dataclass
class Container:
    """
    Represents an inventory container.
    
    Attributes:
        id: Container ID
        type: Container type
        title: Container title
        items: Items in the container
    """
    id: int
    type: int
    title: str
    items: Dict[int, Item]
    
    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'Container':
        """Create a Container from a dictionary."""
        items = {}
        items_data = data.get('Items', data.get('items', {}))
        if isinstance(items_data, dict):
            for slot, item_data in items_data.items():
                items[int(slot)] = Item.from_dict(item_data)
        
        return cls(
            id=data.get('ID', data.get('id', 0)),
            type=data.get('Type', data.get('type', 0)),
            title=data.get('Title', data.get('title', '')),
            items=items
        )


@dataclass 
class VillagerTrade:
    """Represents a villager trade."""
    input_item1: Item
    input_item2: Optional[Item]
    output_item: Item
    trade_disabled: bool
    trade_uses: int
    max_trade_uses: int
    xp: int
    special_price: int
    price_multiplier: float
    demand: int
    
    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'VillagerTrade':
        """Create a VillagerTrade from a dictionary."""
        return cls(
            input_item1=Item.from_dict(data.get('InputItem1', {})),
            input_item2=Item.from_dict(data.get('InputItem2')) if data.get('InputItem2') else None,
            output_item=Item.from_dict(data.get('OutputItem', {})),
            trade_disabled=data.get('TradeDisabled', False),
            trade_uses=data.get('TradeUses', 0),
            max_trade_uses=data.get('MaxTradeUses', 0),
            xp=data.get('Xp', 0),
            special_price=data.get('SpecialPrice', 0),
            price_multiplier=data.get('PriceMultiplier', 0.0),
            demand=data.get('Demand', 0)
        )
