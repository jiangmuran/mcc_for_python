# MccPy API 文档

MccPy 是一个用于与 Minecraft Console Client (MCC) WebSocket 服务器通信的 Python 客户端库。

## 目录

- [快速开始](#快速开始)
- [安装](#安装)
- [客户端配置](#客户端配置)
- [ChatBot 使用指南](#chatbot-使用指南)
- [命令队列系统](#命令队列系统)
- [所有命令方法](#所有命令方法)
- [所有事件方法](#所有事件方法)
- [类型定义](#类型定义)
- [枚举类型](#枚举类型)
- [错误处理](#错误处理)
- [完整使用示例](#完整使用示例)

---

## 快速开始

```python
from mccpy import MccClient, ChatBot, Options, LogLevel

class MyBot(ChatBot):
    def on_game_joined(self):
        print("游戏已加入！")
        location = self.get_current_location()
        print(f"当前位置: {location}")
    
    def on_chat_public(self, username: str, message: str, raw_text: str):
        print(f"{username}: {message}")

# 创建配置
options = Options(
    host="127.0.0.1",
    port=8043,
    password="wspass12345",
    chat_bot=MyBot(),
    logging_enabled=True
)

# 创建客户端并连接
client = MccClient(options)
client.connect()

# 等待初始化完成
client.wait_for_ready()

# 保持运行
import time
try:
    while True:
        time.sleep(1)
except KeyboardInterrupt:
    client.disconnect()
```

---

## 安装

### 依赖

```bash
pip install websocket-client
```

### 使用

将 `mccpy` 目录复制到您的项目中，然后导入：

```python
from mccpy import MccClient, ChatBot, Options
```

---

## 客户端配置

### Options 类

```python
from mccpy import Options, ChatBot, LogLevel

options = Options(
    host="127.0.0.1",              # 必需：WebSocket 服务器地址
    port=8043,                     # 必需：WebSocket 服务器端口
    chat_bot=MyBot(),              # 必需：ChatBot 实例
    password="wspass12345",        # 可选：认证密码
    session_name="my_session",     # 可选：会话名称（1-32字符）
    logging_enabled=True,          # 可选：启用日志（默认 True）
    log_levels=LogLevel.ALL,       # 可选：日志级别（默认 INFO|WARN|ERROR）
    logger=None,                   # 可选：自定义日志器（默认 ConsoleLogger）
    execution_timeout=5.0,         # 可选：命令执行超时（秒，默认 5.0）
    reconnect=False,               # 可选：自动重连（默认 False）
    reconnect_timeout=30.0,        # 可选：重连延迟（秒，默认 30.0）
    reconnect_attempts=10          # 可选：最大重连次数（默认 10）
)
```

### 参数说明

| 参数 | 类型 | 必需 | 默认值 | 说明 |
|------|------|------|--------|------|
| `host` | str | ✓ | - | WebSocket 服务器地址 |
| `port` | int | ✓ | - | WebSocket 服务器端口 (0-65535) |
| `chat_bot` | ChatBot | ✓ | - | ChatBot 实例 |
| `password` | str | × | None | 认证密码 |
| `session_name` | str | × | None | 会话名称 (1-32字符) |
| `logging_enabled` | bool | × | True | 是否启用日志 |
| `log_levels` | LogLevel | × | INFO\|WARN\|ERROR | 日志级别 |
| `logger` | Logger | × | ConsoleLogger | 日志器实例 |
| `execution_timeout` | float | × | 5.0 | 命令执行超时（秒） |
| `reconnect` | bool | × | False | 是否自动重连 |
| `reconnect_timeout` | float | × | 30.0 | 重连延迟（秒） |
| `reconnect_attempts` | int | × | 10 | 最大重连次数 |

### LogLevel 日志级别

```python
from mccpy import LogLevel

LogLevel.NONE    # 无日志
LogLevel.INFO    # 信息日志
LogLevel.WARN    # 警告日志
LogLevel.ERROR   # 错误日志
LogLevel.DEBUG   # 调试日志
LogLevel.ALL     # 所有日志

# 可以组合使用
log_levels = LogLevel.INFO | LogLevel.ERROR
```

---

## ChatBot 使用指南

### 创建自定义 Bot

继承 `ChatBot` 类并覆盖事件方法：

```python
from mccpy import ChatBot, Location

class MyBot(ChatBot):
    def on_game_joined(self):
        """游戏加入时调用"""
        print("已加入游戏！")
        
        # 获取当前位置
        location = self.get_current_location()
        print(f"位置: {location}")
        
        # 获取用户名
        username = self.get_username()
        print(f"用户名: {username}")
    
    def on_chat_public(self, username: str, message: str, raw_text: str):
        """收到公共聊天消息时调用"""
        print(f"[聊天] {username}: {message}")
        
        # 响应命令
        if message == "!location":
            loc = self.get_current_location()
            self.log_to_console(f"位置: {loc}")
    
    def on_entity_spawn(self, entity):
        """实体生成时调用"""
        print(f"实体生成: {entity}")
```

### 命令调用方式

所有命令都是同步的，会自动排队执行：

```python
class MyBot(ChatBot):
    def on_game_joined(self):
        # 命令会按顺序执行
        location = self.get_current_location()  # 第1个执行
        entities = self.get_entities()          # 第2个执行
        username = self.get_username()          # 第3个执行
        
        # 移动到新位置
        new_loc = Location(100, 64, 200)
        self.move_to_location(new_loc)          # 第4个执行
```

---

## 命令队列系统

MccPy 使用命令队列确保命令按顺序执行。每个命令必须等待响应后才会执行下一个命令。

### 队列工作原理

1. 用户调用命令方法（如 `get_current_location()`）
2. 命令被封装并加入队列
3. 队列处理线程发送命令到 MCC
4. 等待响应（带超时）
5. 收到响应后返回结果
6. 处理下一个命令

### 队列管理方法

```python
# 获取队列大小
size = client.get_queue_size()

# 检查是否正在执行命令
is_executing = client.is_executing()

# 等待所有命令完成
client.wait_for_queue_completion(timeout=30)
```

### 超时处理

如果命令超时，会抛出 `TimeoutError`：

```python
try:
    result = self.get_current_location()
except TimeoutError:
    print("命令超时！")
```

---

## 所有命令方法

### 日志命令

| 方法 | 参数 | 返回值 | 说明 |
|------|------|--------|------|
| `log_to_console(message)` | message: str | bool | 向 MCC 控制台输出日志 |
| `log_debug_to_console(message)` | message: str | bool | 向 MCC 控制台输出调试日志 |
| `log_to_console_translated(message)` | message: str | bool | 向 MCC 控制台输出翻译后的日志 |
| `log_debug_to_console_translated(message)` | message: str | bool | 向 MCC 控制台输出翻译后的调试日志 |

**示例：**

```python
self.log_to_console("Hello from MccPy!")
self.log_debug_to_console("Debug info")
```

### 连接管理命令

| 方法 | 参数 | 返回值 | 说明 |
|------|------|--------|------|
| `reconnect_to_the_server(extra_attempts, delay_seconds)` | extra_attempts: int = -1, delay_seconds: int = 5 | bool | 重新连接到服务器 |
| `disconnect_and_exit()` | 无 | bool | 断开连接并退出 MCC |
| `run_script(script_name)` | script_name: str | bool | 运行 MCC 脚本 |

**示例：**

```python
# 重连服务器（无限尝试，每次间隔5秒）
self.reconnect_to_the_server(-1, 5)

# 运行脚本
self.run_script("my_script.cs")
```

### 地形与移动命令

| 方法 | 参数 | 返回值 | 说明 |
|------|------|--------|------|
| `get_terrain_enabled()` | 无 | bool | 获取地形处理是否启用 |
| `set_terrain_enabled(enabled)` | enabled: bool | bool | 设置地形处理开关 |
| `get_entity_handling_enabled()` | 无 | bool | 获取实体处理是否启用 |
| `sneak(toggle)` | toggle: bool | bool | 切换潜行状态 |
| `send_entity_action(action_type)` | action_type: EntityActionType | bool | 发送实体动作 |
| `get_current_location()` | 无 | Location | 获取当前位置 |
| `move_to_location(location, ...)` | location: Location, allow_unsafe: bool = False, allow_direct_teleport: bool = False, max_offset: int = 0, min_offset: int = 0 | bool | 移动到指定位置 |
| `client_is_moving()` | 无 | bool | 检查是否正在移动 |
| `look_at_location(location)` | location: Location | bool | 看向指定位置 |

**示例：**

```python
from mccpy import Location, EntityActionType

# 获取当前位置
location = self.get_current_location()
print(f"X={location.x}, Y={location.y}, Z={location.z}")

# 移动到新位置
target = Location(100, 64, 200)
self.move_to_location(target)

# 潜行
self.sneak(True)

# 开始冲刺
self.send_entity_action(EntityActionType.START_SPRINTING)
```

### 方块交互命令

| 方法 | 参数 | 返回值 | 说明 |
|------|------|--------|------|
| `dig_block(location, swing_arms, look_at_block)` | location: Location, swing_arms: bool = True, look_at_block: bool = True | bool | 挖掘方块 |
| `send_place_block(location, direction, hand)` | location: Location, direction: Direction, hand: Hand = Hand.MAIN_HAND | bool | 放置方块 |

**示例：**

```python
from mccpy import Location, Direction, Hand

# 挖掘方块
block_loc = Location(100, 64, 200)
self.dig_block(block_loc)

# 放置方块
self.send_place_block(block_loc, Direction.UP, Hand.MAIN_HAND)
```

### 世界信息命令

| 方法 | 参数 | 返回值 | 说明 |
|------|------|--------|------|
| `get_world()` | 无 | Dict | 获取世界信息 |
| `get_timestamp()` | 无 | str | 获取当前时间戳 |

**示例：**

```python
world = self.get_world()
print(f"世界: {world}")

timestamp = self.get_timestamp()
print(f"时间: {timestamp}")
```

### 实体交互命令

| 方法 | 参数 | 返回值 | 说明 |
|------|------|--------|------|
| `get_entities()` | 无 | List[Entity] | 获取周围实体 |
| `interact_entity(entity_id, interaction_type, hand)` | entity_id: int, interaction_type: InteractType, hand: Hand = Hand.MAIN_HAND | bool | 与实体交互 |
| `send_animation(hand)` | hand: Hand = Hand.MAIN_HAND | bool | 发送动画（挥手） |

**示例：**

```python
from mccpy import InteractType, Hand

# 获取所有实体
entities = self.get_entities()
for entity in entities:
    print(f"实体: {entity.id} - {entity.type}")

# 与实体交互
self.interact_entity(123, InteractType.INTERACT, Hand.MAIN_HAND)

# 挥手动画
self.send_animation(Hand.MAIN_HAND)
```

### 玩家信息命令

| 方法 | 参数 | 返回值 | 说明 |
|------|------|--------|------|
| `get_username()` | 无 | str | 获取当前用户名 |
| `get_user_uuid()` | 无 | str | 获取当前用户 UUID |
| `get_gamemode()` | 无 | str | 获取当前游戏模式 |
| `get_yaw()` | 无 | float | 获取当前偏航角 |
| `get_pitch()` | 无 | float | 获取当前俯仰角 |
| `get_online_players()` | 无 | List[str] | 获取在线玩家列表 |
| `get_online_players_with_uuid()` | 无 | Dict[str, str] | 获取在线玩家及 UUID |
| `get_players_latency()` | 无 | Dict[str, int] | 获取玩家延迟信息 |

**示例：**

```python
# 获取玩家信息
username = self.get_username()
uuid = self.get_user_uuid()
gamemode = self.get_gamemode()

print(f"用户名: {username}")
print(f"UUID: {uuid}")
print(f"游戏模式: {gamemode}")

# 获取在线玩家
players = self.get_online_players()
print(f"在线玩家: {players}")
```

### 服务器信息命令

| 方法 | 参数 | 返回值 | 说明 |
|------|------|--------|------|
| `get_server_host()` | 无 | str | 获取服务器地址 |
| `get_server_port()` | 无 | int | 获取服务器端口 |
| `get_server_tps()` | 无 | float | 获取服务器 TPS |
| `get_protocol_version()` | 无 | int | 获取协议版本 |
| `get_max_chat_message_length()` | 无 | int | 获取最大聊天消息长度 |

**示例：**

```python
host = self.get_server_host()
port = self.get_server_port()
tps = self.get_server_tps()

print(f"服务器: {host}:{port}")
print(f"TPS: {tps}")
```

### 物品与库存命令

| 方法 | 参数 | 返回值 | 说明 |
|------|------|--------|------|
| `get_inventory_enabled()` | 无 | bool | 获取库存处理是否启用 |
| `get_player_inventory()` | 无 | Dict | 获取玩家库存 |
| `get_inventories()` | 无 | List[Dict] | 获取所有打开的容器 |
| `set_slot(slot_id)` | slot_id: int | bool | 设置活动槽位 |
| `get_current_slot()` | 无 | int | 获取当前活动槽位 |
| `change_slot(slot_id)` | slot_id: int | bool | 切换活动槽位 |
| `window_action(window_id, slot_id, action_type)` | window_id: int, slot_id: int, action_type: WindowActionType | bool | 执行窗口操作 |
| `clear_inventories()` | 无 | bool | 清除库存列表 |
| `close_inventory(window_id)` | window_id: int | bool | 关闭容器 |
| `use_item_in_hand()` | 无 | bool | 使用手持物品 |

**示例：**

```python
from mccpy import WindowActionType

# 获取库存
inventory = self.get_player_inventory()

# 切换槽位
self.change_slot(0)  # 切换到第一个槽位

# 使用物品
self.use_item_in_hand()

# 执行库存操作
self.window_action(0, 36, WindowActionType.LEFT_CLICK)
```

### 创造模式命令

| 方法 | 参数 | 返回值 | 说明 |
|------|------|--------|------|
| `creative_give(slot, item_type, count, nbt)` | slot: int, item_type: int, count: int, nbt: str = None | bool | 创造模式给予物品 |
| `creative_delete(slot)` | slot: int | bool | 创造模式删除物品 |

**示例：**

```python
# 给予物品（石头，64个）
self.creative_give(36, 1, 64)

# 删除槽位物品
self.creative_delete(36)
```

### 其他游戏命令

| 方法 | 参数 | 返回值 | 说明 |
|------|------|--------|------|
| `respawn()` | 无 | bool | 重生 |
| `update_sign(location, line1, line2, line3, line4)` | location: Location, line1-4: str | bool | 更新告示牌 |
| `select_trade(selected_slot)` | selected_slot: int | bool | 选择村民交易 |
| `update_command_block(location, command, mode, flags)` | location: Location, command: str, mode: CommandBlockMode, flags: CommandBlockFlags | bool | 更新命令方块 |

**示例：**

```python
from mccpy import Location, CommandBlockMode, CommandBlockFlags

# 重生
self.respawn()

# 更新告示牌
sign_loc = Location(100, 64, 200)
self.update_sign(sign_loc, "第一行", "第二行", "第三行", "第四行")

# 选择交易
self.select_trade(0)
```

---

## 所有事件方法

### 生命周期事件

| 方法 | 参数 | 说明 |
|------|------|------|
| `on_initialize()` | 无 | 初始化完成时调用 |
| `on_destroy()` | 无 | 销毁/断开时调用 |
| `on_game_joined()` | 无 | 加入游戏时调用 |
| `on_event_error(event, error)` | event: str, error: str | 事件处理错误时调用 |
| `on_unhandled_event(event, data)` | event: str, data: Any | 未处理的事件 |

**示例：**

```python
def on_initialize(self):
    print("Bot 初始化完成！")

def on_game_joined(self):
    print("已加入游戏！")

def on_destroy(self):
    print("Bot 已断开！")
```

### 聊天事件

| 方法 | 参数 | 说明 |
|------|------|------|
| `on_chat_public(username, message, raw_text)` | username: str, message: str, raw_text: str | 收到公共聊天消息 |
| `on_chat_private(sender, message, raw_text)` | sender: str, message: str, raw_text: str | 收到私聊消息 |
| `on_chat_raw(text, json_data)` | text: str, json_data: Any | 收到任何聊天消息 |
| `on_teleport_request(sender, raw_text)` | sender: str, raw_text: str | 收到传送请求 |

**示例：**

```python
def on_chat_public(self, username: str, message: str, raw_text: str):
    print(f"[聊天] {username}: {message}")
    
    if message.startswith("!"):
        # 处理命令
        self.handle_command(username, message)

def on_chat_private(self, sender: str, message: str, raw_text: str):
    print(f"[私聊] {sender}: {message}")

def on_teleport_request(self, sender: str, raw_text: str):
    print(f"收到来自 {sender} 的传送请求")
```

### 实体事件

| 方法 | 参数 | 说明 |
|------|------|------|
| `on_entity_spawn(entity)` | entity: Entity | 实体生成 |
| `on_entity_despawn(entity)` | entity: Entity | 实体消失 |
| `on_entity_move(entity)` | entity: Entity | 实体移动 |
| `on_entity_animation(entity, animation)` | entity: Entity, animation: int | 实体动画 |
| `on_entity_equipment(entity, slot, item)` | entity: Entity, slot: int, item: Item | 实体装备变化 |
| `on_entity_effect(entity, effect, amplifier, duration, flags)` | entity: Entity, effect: str, amplifier: int, duration: int, flags: int | 实体效果 |
| `on_entity_health(entity, health)` | entity: Entity, health: float | 实体生命值变化 |
| `on_entity_metadata(entity, metadata)` | entity: Entity, metadata: Dict | 实体元数据更新 |
| `on_block_break_animation(entity, location, stage)` | entity: Entity, location: Location, stage: int | 方块破坏动画 |

**示例：**

```python
def on_entity_spawn(self, entity):
    print(f"实体生成: {entity.id} 类型={entity.type}")

def on_entity_move(self, entity):
    # 注意：移动事件可能非常频繁
    pass

def on_entity_health(self, entity, health):
    print(f"实体 {entity.id} 生命值: {health}")
```

### 玩家事件

| 方法 | 参数 | 说明 |
|------|------|------|
| `on_player_join(uuid, name)` | uuid: str, name: str | 玩家加入服务器 |
| `on_player_leave(uuid, name)` | uuid: str, name: str | 玩家离开服务器 |
| `on_player_property(prop)` | prop: Dict | 玩家属性更新 |
| `on_player_status(status_id)` | status_id: int | 玩家状态变化 |
| `on_gamemode_update(player_name, uuid, game_mode)` | player_name: str, uuid: str, game_mode: str | 游戏模式变化 |
| `on_latency_update(player_name, uuid, latency)` | player_name: str, uuid: str, latency: int | 延迟更新 |

**示例：**

```python
def on_player_join(self, uuid: str, name: str):
    print(f"玩家加入: {name} ({uuid})")

def on_player_leave(self, uuid: str, name: str):
    print(f"玩家离开: {name}")

def on_gamemode_update(self, player_name: str, uuid: str, game_mode: str):
    print(f"{player_name} 游戏模式变为: {game_mode}")
```

### 游戏状态事件

| 方法 | 参数 | 说明 |
|------|------|------|
| `on_health_update(health, food)` | health: float, food: int | 生命值更新 |
| `on_set_experience(experience_bar, level, total_experience)` | experience_bar: float, level: int, total_experience: int | 经验值更新 |
| `on_held_item_change(item_slot)` | item_slot: int | 手持物品变化 |
| `on_death()` | 无 | 死亡 |
| `on_respawn()` | 无 | 重生 |
| `on_disconnect(reason, message)` | reason: str, message: str | 断开连接 |

**示例：**

```python
def on_health_update(self, health: float, food: int):
    print(f"生命值: {health}, 饥饿值: {food}")
    
    if health < 5:
        print("生命值过低！")

def on_death(self):
    print("你死了！")
    self.respawn()

def on_disconnect(self, reason: str, message: str):
    print(f"断开连接: {reason} - {message}")
```

### 世界事件

| 方法 | 参数 | 说明 |
|------|------|------|
| `on_time_update(world_age, time_of_day)` | world_age: int, time_of_day: int | 时间更新 |
| `on_server_tps_update(tps)` | tps: float | 服务器 TPS 更新 |
| `on_explosion(location, strength, record_count)` | location: Location, strength: float, record_count: int | 爆炸事件 |

**示例：**

```python
def on_time_update(self, world_age: int, time_of_day: int):
    # time_of_day: 0-24000
    if time_of_day == 0:
        print("天亮了！")
    elif time_of_day == 13000:
        print("天黑了！")

def on_explosion(self, location, strength: float, record_count: int):
    print(f"爆炸！位置: {location}, 强度: {strength}")
```

### 库存事件

| 方法 | 参数 | 说明 |
|------|------|------|
| `on_inventory_update(inventory_id)` | inventory_id: int | 库存更新 |
| `on_inventory_open(inventory_id)` | inventory_id: int | 库存打开 |
| `on_inventory_close(inventory_id)` | inventory_id: int | 库存关闭 |

**示例：**

```python
def on_inventory_open(self, inventory_id: int):
    print(f"打开库存: {inventory_id}")

def on_inventory_close(self, inventory_id: int):
    print(f"关闭库存: {inventory_id}")
```

### 其他事件

| 方法 | 参数 | 说明 |
|------|------|------|
| `on_title(action, title_text, subtitle_text, action_bar_text, fade_in, stay, raw_json)` | 多个参数 | 标题显示 |
| `on_map_data(...)` | 多个参数 | 地图数据 |
| `on_trade_list(window_id, trades, villager_info)` | window_id: int, trades: Any, villager_info: Any | 交易列表 |
| `on_scoreboard_objective(...)` | 多个参数 | 记分板目标 |
| `on_update_score(...)` | 多个参数 | 分数更新 |
| `on_internal_command(command, parameters, result)` | command: str, parameters: str, result: str | 内部命令执行 |
| `on_network_packet(packet_id, is_login, is_inbound, packet_data)` | 多个参数 | 网络数据包 |

---

## 类型定义

### Location

表示世界中的位置。

```python
from mccpy import Location

# 创建位置
loc = Location(x=100.5, y=64.0, z=-200.5)

# 属性
print(loc.x, loc.y, loc.z)

# 计算距离
other = Location(110, 64, -200)
distance = loc.distance_to(other)

# 从字典创建
loc = Location.from_dict({'x': 100, 'y': 64, 'z': 200})

# 转换为字典
data = loc.to_dict()
```

### Entity

表示游戏中的实体。

```python
from mccpy import Entity

# 属性
entity.id          # 实体 ID
entity.uuid        # 实体 UUID
entity.name        # 实体名称（玩家）
entity.type        # 实体类型
entity.location    # 位置 (Location)
entity.yaw         # 偏航角
entity.pitch       # 俯仰角
entity.health      # 生命值
entity.pose        # 姿态
entity.metadata    # 元数据
entity.equipment   # 装备
```

### Item

表示物品。

```python
from mccpy import Item

# 属性
item.type          # 物品类型 ID
item.count         # 数量
item.is_empty      # 是否为空
item.display_name  # 显示名称
item.lores         # 描述文字
item.damage        # 损坏值
item.nbt           # NBT 数据
```

### MapIcon

表示地图图标。

```python
from mccpy import MapIcon

# 属性
icon.type          # 图标类型
icon.x             # X 坐标
icon.z             # Z 坐标
icon.direction     # 方向
icon.display_name  # 显示名称
```

---

## 枚举类型

### Direction (方向)

```python
from mccpy import Direction

Direction.DOWN   # 0 - 下
Direction.UP     # 1 - 上
Direction.NORTH  # 2 - 北
Direction.SOUTH  # 3 - 南
Direction.WEST   # 4 - 西
Direction.EAST   # 5 - 东
```

### Hand (手)

```python
from mccpy import Hand

Hand.MAIN_HAND  # 0 - 主手
Hand.OFF_HAND   # 1 - 副手
```

### InteractType (交互类型)

```python
from mccpy import InteractType

InteractType.INTERACT     # 0 - 交互
InteractType.ATTACK       # 1 - 攻击
InteractType.INTERACT_AT  # 2 - 在特定位置交互
```

### EntityActionType (实体动作)

```python
from mccpy import EntityActionType

EntityActionType.START_SNEAKING       # 开始潜行
EntityActionType.STOP_SNEAKING        # 停止潜行
EntityActionType.LEAVE_BED            # 离开床
EntityActionType.START_SPRINTING      # 开始冲刺
EntityActionType.STOP_SPRINTING       # 停止冲刺
EntityActionType.START_HORSE_JUMP     # 开始马跳跃
EntityActionType.STOP_HORSE_JUMP      # 停止马跳跃
EntityActionType.OPEN_HORSE_INVENTORY # 打开马库存
EntityActionType.START_ELYTRA_FLYING  # 开始鞘翅飞行
```

### WindowActionType (窗口操作)

```python
from mccpy import WindowActionType

WindowActionType.LEFT_CLICK        # 左键点击
WindowActionType.RIGHT_CLICK       # 右键点击
WindowActionType.MIDDLE_CLICK      # 中键点击
WindowActionType.SHIFT_CLICK       # Shift+点击
WindowActionType.DROP_ITEM         # 丢弃单个物品
WindowActionType.DROP_ITEM_STACK   # 丢弃整组物品
# ... 更多拖拽操作
```

### EntityType (实体类型)

包含所有 Minecraft 实体类型的枚举（PLAYER, ZOMBIE, CREEPER 等）。

### EntityPose (实体姿态)

```python
from mccpy import EntityPose

EntityPose.STANDING      # 站立
EntityPose.FALL_FLYING   # 飞行下落
EntityPose.SLEEPING      # 睡觉
EntityPose.SWIMMING      # 游泳
EntityPose.SPIN_ATTACK   # 旋转攻击
EntityPose.SNEAKING      # 潜行
EntityPose.DYING         # 死亡
```

---

## 错误处理

### 常见异常

```python
from mccpy import MccClient, ChatBot, Options

class MyBot(ChatBot):
    def on_game_joined(self):
        try:
            location = self.get_current_location()
        except TimeoutError:
            print("命令超时！")
        except Exception as e:
            print(f"命令失败: {e}")

# 连接错误处理
try:
    client = MccClient(options)
    client.connect()
except Exception as e:
    print(f"连接失败: {e}")
```

### 事件错误处理

```python
class MyBot(ChatBot):
    def on_event_error(self, event: str, error: str):
        print(f"事件 {event} 处理错误: {error}")
```

---

## 完整使用示例

### 自动化挖矿 Bot

```python
from mccpy import MccClient, ChatBot, Options, Location, Direction, Hand
import time

class MiningBot(ChatBot):
    def __init__(self):
        super().__init__()
        self.mining = False
    
    def on_game_joined(self):
        print("挖矿 Bot 已就绪！")
        print("输入 !mine 开始挖矿")
    
    def on_chat_public(self, username: str, message: str, raw_text: str):
        if message == "!mine":
            self.start_mining()
        elif message == "!stop":
            self.mining = False
            print("停止挖矿")
    
    def start_mining(self):
        self.mining = True
        print("开始挖矿...")
        
        location = self.get_current_location()
        
        for i in range(10):
            if not self.mining:
                break
            
            # 挖前方的方块
            target = Location(
                int(location.x) + i + 1,
                int(location.y),
                int(location.z)
            )
            
            print(f"挖掘: {target}")
            self.dig_block(target)
            
            # 移动到挖掘位置
            self.move_to_location(target)

# 运行
options = Options(
    host="127.0.0.1",
    port=8043,
    password="wspass12345",
    chat_bot=MiningBot()
)

client = MccClient(options)
client.connect()
client.wait_for_ready()

try:
    while True:
        time.sleep(1)
except KeyboardInterrupt:
    client.disconnect()
```

### 聊天响应 Bot

```python
from mccpy import MccClient, ChatBot, Options
import time

class ChatResponseBot(ChatBot):
    def on_game_joined(self):
        print("聊天 Bot 已就绪！")
    
    def on_chat_public(self, username: str, message: str, raw_text: str):
        # 忽略自己的消息
        my_name = self.get_username()
        if username == my_name:
            return
        
        # 响应问候
        if "hello" in message.lower() or "hi" in message.lower():
            self.log_to_console(f"你好 {username}!")
        
        # 响应位置查询
        if message == "!where":
            loc = self.get_current_location()
            self.log_to_console(
                f"我在 X={int(loc.x)} Y={int(loc.y)} Z={int(loc.z)}"
            )
        
        # 响应在线玩家查询
        if message == "!players":
            players = self.get_online_players()
            self.log_to_console(f"在线玩家 ({len(players)}): {', '.join(players)}")
    
    def on_player_join(self, uuid: str, name: str):
        self.log_to_console(f"欢迎 {name} 加入服务器!")
    
    def on_player_leave(self, uuid: str, name: str):
        self.log_to_console(f"再见 {name}!")

# 运行
options = Options(
    host="127.0.0.1",
    port=8043,
    password="wspass12345",
    chat_bot=ChatResponseBot(),
    reconnect=True,
    reconnect_attempts=5
)

client = MccClient(options)
client.connect()

try:
    while True:
        time.sleep(1)
except KeyboardInterrupt:
    client.disconnect()
```

### 监控 Bot

```python
from mccpy import MccClient, ChatBot, Options, EntityType
import time

class MonitorBot(ChatBot):
    def on_game_joined(self):
        print("监控 Bot 已启动")
    
    def on_entity_spawn(self, entity):
        # 监控敌对生物
        hostile_types = [
            EntityType.ZOMBIE,
            EntityType.SKELETON,
            EntityType.CREEPER,
            EntityType.SPIDER
        ]
        
        if entity.type in hostile_types:
            print(f"警告: 发现敌对生物 {entity.type} 在 {entity.location}")
    
    def on_health_update(self, health: float, food: int):
        if health < 10:
            print(f"警告: 生命值过低! ({health})")
        if food < 6:
            print(f"警告: 饥饿值过低! ({food})")
    
    def on_explosion(self, location, strength: float, record_count: int):
        print(f"爆炸! 位置: {location}, 强度: {strength}")
    
    def on_death(self):
        print("你死了! 正在重生...")
        self.respawn()

# 运行
options = Options(
    host="127.0.0.1",
    port=8043,
    password="wspass12345",
    chat_bot=MonitorBot()
)

client = MccClient(options)
client.connect()

try:
    while True:
        time.sleep(1)
except KeyboardInterrupt:
    client.disconnect()
```

---

## 最佳实践

1. **始终等待初始化完成**

```python
client.connect()
client.wait_for_ready()  # 等待连接和初始化完成
```

2. **处理命令超时**

```python
try:
    result = self.get_current_location()
except TimeoutError:
    self.log_to_console("命令超时，重试中...")
```

3. **使用事件处理而非轮询**

```python
# 好: 使用事件
def on_health_update(self, health, food):
    if health < 10:
        self.handle_low_health()

# 坏: 轮询
while True:
    # 不要这样做
    pass
```

4. **优雅关闭**

```python
try:
    while True:
        time.sleep(1)
except KeyboardInterrupt:
    client.wait_for_queue_completion()  # 等待命令完成
    client.disconnect()
```

5. **使用类型提示**

```python
from mccpy import Location, Entity

def on_entity_spawn(self, entity: Entity) -> None:
    location: Location = entity.location
    print(f"实体生成在 {location}")
```

---

## 版本历史

- **1.0.0** - 初始版本
  - 完整的命令支持（50+ 个命令）
  - 完整的事件支持（30+ 个事件）
  - 命令队列系统
  - 类型定义和枚举
