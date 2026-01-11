# -*- coding: utf-8 -*-
"""
All enum types used by MccPy.
"""

from enum import IntEnum, auto


class Direction(IntEnum):
    """Block face direction."""
    DOWN = 0
    UP = 1
    NORTH = 2
    SOUTH = 3
    WEST = 4
    EAST = 5


class Hand(IntEnum):
    """Player hand."""
    MAIN_HAND = 0
    OFF_HAND = 1


class InteractType(IntEnum):
    """Entity interaction type."""
    INTERACT = 0
    ATTACK = 1
    INTERACT_AT = 2


class EntityActionType(IntEnum):
    """Entity action type."""
    START_SNEAKING = 0
    STOP_SNEAKING = 1
    LEAVE_BED = 2
    START_SPRINTING = 3
    STOP_SPRINTING = 4
    START_HORSE_JUMP = 5
    STOP_HORSE_JUMP = 6
    OPEN_HORSE_INVENTORY = 7
    START_ELYTRA_FLYING = 8


class WindowActionType(IntEnum):
    """Inventory window action type."""
    LEFT_CLICK = 0
    RIGHT_CLICK = 1
    MIDDLE_CLICK = 2
    SHIFT_CLICK = 3
    DROP_ITEM = 4
    DROP_ITEM_STACK = 5
    START_DRAG_LEFT = 6
    START_DRAG_RIGHT = 7
    START_DRAG_MIDDLE = 8
    END_DRAG = 9
    ADD_DRAG_LEFT = 10
    ADD_DRAG_RIGHT = 11
    ADD_DRAG_MIDDLE = 12


class CommandBlockMode(IntEnum):
    """Command block mode."""
    SEQUENCE = 0
    AUTO = 1
    REDSTONE = 2


class CommandBlockFlags(IntEnum):
    """Command block flags."""
    TRACK_OUTPUT = 0x01
    CONDITIONAL = 0x02
    AUTOMATIC = 0x04


class EntityType(IntEnum):
    """Minecraft entity types."""
    AREA_EFFECT_CLOUD = 0
    ARMOR_STAND = 1
    ARROW = 2
    AXOLOTL = 3
    BAT = 4
    BEE = 5
    BLAZE = 6
    BOAT = 7
    CAT = 8
    CAVE_SPIDER = 9
    CHEST_MINECART = 10
    CHICKEN = 11
    COD = 12
    COMMAND_BLOCK_MINECART = 13
    COW = 14
    CREEPER = 15
    DOLPHIN = 16
    DONKEY = 17
    DRAGON_FIREBALL = 18
    DROWNED = 19
    EGG = 20
    ELDER_GUARDIAN = 21
    END_CRYSTAL = 22
    ENDER_DRAGON = 23
    ENDERMAN = 24
    ENDERMITE = 25
    ENDER_PEARL = 26
    EVOKER = 27
    EVOKER_FANGS = 28
    EXPERIENCE_BOTTLE = 29
    EXPERIENCE_ORB = 30
    EYE_OF_ENDER = 31
    FALLING_BLOCK = 32
    FIREBALL = 33
    FIREWORK_ROCKET = 34
    FISHING_BOBBER = 35
    FOX = 36
    FURNACE_MINECART = 37
    GHAST = 38
    GIANT = 39
    GLOW_ITEM_FRAME = 40
    GLOW_SQUID = 41
    GOAT = 42
    GUARDIAN = 43
    HOGLIN = 44
    HOPPER_MINECART = 45
    HORSE = 46
    HUSK = 47
    ILLUSIONER = 48
    IRON_GOLEM = 49
    ITEM = 50
    ITEM_FRAME = 51
    LEASH_KNOT = 52
    LIGHTNING_BOLT = 53
    LLAMA = 54
    LLAMA_SPIT = 55
    MAGMA_CUBE = 56
    MARKER = 57
    MINECART = 58
    MOOSHROOM = 59
    MULE = 60
    OCELOT = 61
    PAINTING = 62
    PANDA = 63
    PARROT = 64
    PHANTOM = 65
    PIG = 66
    PIGLIN = 67
    PIGLIN_BRUTE = 68
    PILLAGER = 69
    PLAYER = 70
    POLAR_BEAR = 71
    POTION = 72
    PUFFERFISH = 73
    RABBIT = 74
    RAVAGER = 75
    SALMON = 76
    SHEEP = 77
    SHULKER = 78
    SHULKER_BULLET = 79
    SILVERFISH = 80
    SKELETON = 81
    SKELETON_HORSE = 82
    SLIME = 83
    SMALL_FIREBALL = 84
    SNOWBALL = 85
    SNOW_GOLEM = 86
    SPAWNER_MINECART = 87
    SPECTRAL_ARROW = 88
    SPIDER = 89
    SQUID = 90
    STRAY = 91
    STRIDER = 92
    TNT = 93
    TNT_MINECART = 94
    TRADER_LLAMA = 95
    TRIDENT = 96
    TROPICAL_FISH = 97
    TURTLE = 98
    VEX = 99
    VILLAGER = 100
    VINDICATOR = 101
    WANDERING_TRADER = 102
    WITCH = 103
    WITHER = 104
    WITHER_SKELETON = 105
    WITHER_SKULL = 106
    WOLF = 107
    ZOGLIN = 108
    ZOMBIE = 109
    ZOMBIE_HORSE = 110
    ZOMBIE_VILLAGER = 111
    ZOMBIFIED_PIGLIN = 112


class EntityPose(IntEnum):
    """Entity pose."""
    STANDING = 0
    FALL_FLYING = 1
    SLEEPING = 2
    SWIMMING = 3
    SPIN_ATTACK = 4
    SNEAKING = 5
    DYING = 6


class MapIconType(IntEnum):
    """Map icon type."""
    WHITE_ARROW = 0
    GREEN_ARROW = 1
    RED_ARROW = 2
    BLUE_ARROW = 3
    WHITE_CROSS = 4
    RED_POINTER = 5
    WHITE_CIRCLE = 6
    SMALL_WHITE_CIRCLE = 7
    MANSION = 8
    TEMPLE = 9
    WHITE_BANNER = 10
    ORANGE_BANNER = 11
    MAGENTA_BANNER = 12
    LIGHT_BLUE_BANNER = 13
    YELLOW_BANNER = 14
    LIME_BANNER = 15
    PINK_BANNER = 16
    GRAY_BANNER = 17
    LIGHT_GRAY_BANNER = 18
    CYAN_BANNER = 19
    PURPLE_BANNER = 20
    BLUE_BANNER = 21
    BROWN_BANNER = 22
    GREEN_BANNER = 23
    RED_BANNER = 24
    BLACK_BANNER = 25
    TREASURE_MARKER = 26
