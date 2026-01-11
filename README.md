# MccPy - Python MCC 客户端库

MccPy 是一个用于与 Minecraft Console Client (MCC) WebSocket 服务器通信的 Python 客户端库。它提供简洁易用的 API，支持所有 MCC 命令和事件，并使用命令队列确保命令按顺序执行。

## 特性

- ✅ **50+ 个命令方法** - 完整支持所有 MCC WebSocket 命令
- ✅ **30+ 个事件回调** - 完整支持所有 MCC WebSocket 事件
- ✅ **命令队列系统** - 确保命令按顺序执行，避免竞争条件
- ✅ **自动重连机制** - 断开连接时自动重连
- ✅ **完整类型提示** - 良好的 IDE 支持
- ✅ **简洁 API** - 继承 ChatBot 类即可快速开发

## 安装

### 依赖

```bash
pip install websocket-client
```

### 使用

将 `mccpy` 目录复制到您的项目中：

```
your_project/
├── mccpy/
│   ├── __init__.py
│   ├── client.py
│   ├── chatbot.py
│   └── ...
└── your_bot.py
```

## 快速开始

```python
from mccpy import MccClient, ChatBot, Options, Location, LogLevel
import time

class MyBot(ChatBot):
    """自定义机器人"""
    
    def on_game_joined(self):
        """游戏加入时调用"""
        print("✓ 已加入游戏！")
        
        # 获取当前位置
        location = self.get_current_location()
        print(f"当前位置: X={location.x:.1f} Y={location.y:.1f} Z={location.z:.1f}")
        
        # 获取用户名
        username = self.get_username()
        print(f"用户名: {username}")
    
    def on_chat_public(self, username: str, message: str, raw_text: str):
        """收到公共聊天消息时调用"""
        print(f"[聊天] {username}: {message}")
        
        # 响应 !hello 命令
        if message == "!hello":
            self.log_to_console(f"你好 {username}!")
        
        # 响应 !where 命令
        elif message == "!where":
            loc = self.get_current_location()
            self.log_to_console(f"我在 X={int(loc.x)} Y={int(loc.y)} Z={int(loc.z)}")
    
    def on_player_join(self, uuid: str, name: str):
        """玩家加入时调用"""
        print(f"→ 玩家加入: {name}")
    
    def on_player_leave(self, uuid: str, name: str):
        """玩家离开时调用"""
        print(f"← 玩家离开: {name}")
    
    def on_health_update(self, health: float, food: int):
        """生命值更新时调用"""
        if health < 10:
            print(f"⚠ 生命值过低: {health}")
    
    def on_death(self):
        """死亡时调用"""
        print("✗ 你死了！正在重生...")
        self.respawn()

# 创建配置
options = Options(
    host="127.0.0.1",           # MCC WebSocket 服务器地址
    port=8043,                  # MCC WebSocket 服务器端口
    password="wspass12345",     # 认证密码
    chat_bot=MyBot(),           # ChatBot 实例
    logging_enabled=True,       # 启用日志
    log_levels=LogLevel.ALL,    # 日志级别
    execution_timeout=5.0,      # 命令超时时间（秒）
    reconnect=True,             # 自动重连
    reconnect_attempts=5        # 最大重连次数
)

# 创建客户端并连接
client = MccClient(options)
client.connect()

# 等待初始化完成
if client.wait_for_ready(timeout=30):
    print("客户端已就绪！")
else:
    print("连接超时！")
    exit(1)

# 保持运行
try:
    while True:
        time.sleep(1)
except KeyboardInterrupt:
    print("\n正在断开连接...")
    client.wait_for_queue_completion()  # 等待命令完成
    client.disconnect()
    print("已断开连接。")
```

## 命令队列

MccPy 使用命令队列确保命令按顺序执行。所有命令方法都是同步的：

```python
class MyBot(ChatBot):
    def on_game_joined(self):
        # 这些命令会按顺序执行
        location = self.get_current_location()   # 第1个
        entities = self.get_entities()           # 第2个
        players = self.get_online_players()      # 第3个
        
        # 移动和交互
        target = Location(100, 64, 200)
        self.move_to_location(target)            # 第4个
        self.dig_block(target)                   # 第5个
```

## 常用命令

### 移动与位置

```python
# 获取当前位置
location = self.get_current_location()

# 移动到目标位置
self.move_to_location(Location(100, 64, 200))

# 看向位置
self.look_at_location(Location(100, 64, 200))

# 潜行
self.sneak(True)   # 开始潜行
self.sneak(False)  # 停止潜行
```

### 方块交互

```python
from mccpy import Direction, Hand

# 挖掘方块
self.dig_block(Location(100, 64, 200))

# 放置方块
self.send_place_block(Location(100, 65, 200), Direction.UP, Hand.MAIN_HAND)
```

### 实体交互

```python
from mccpy import InteractType

# 获取周围实体
entities = self.get_entities()

# 与实体交互
self.interact_entity(entity_id, InteractType.INTERACT)

# 攻击实体
self.interact_entity(entity_id, InteractType.ATTACK)
```

### 物品与库存

```python
# 获取库存
inventory = self.get_player_inventory()

# 切换槽位
self.change_slot(0)  # 切换到第一个槽位

# 使用手持物品
self.use_item_in_hand()
```

### 信息获取

```python
# 玩家信息
username = self.get_username()
uuid = self.get_user_uuid()
gamemode = self.get_gamemode()

# 服务器信息
host = self.get_server_host()
port = self.get_server_port()
tps = self.get_server_tps()

# 在线玩家
players = self.get_online_players()
```

## 常用事件

```python
class MyBot(ChatBot):
    # 生命周期
    def on_initialize(self): pass
    def on_game_joined(self): pass
    def on_destroy(self): pass
    
    # 聊天
    def on_chat_public(self, username, message, raw_text): pass
    def on_chat_private(self, sender, message, raw_text): pass
    
    # 玩家
    def on_player_join(self, uuid, name): pass
    def on_player_leave(self, uuid, name): pass
    
    # 实体
    def on_entity_spawn(self, entity): pass
    def on_entity_despawn(self, entity): pass
    
    # 状态
    def on_health_update(self, health, food): pass
    def on_death(self): pass
    def on_respawn(self): pass
```

## 类型

```python
from mccpy import Location, Entity, Item
from mccpy import Direction, Hand, InteractType, EntityActionType
```

## 文档

完整 API 文档请参阅 [API.md](API.md)

## 依赖

- Python 3.7+
- websocket-client

## 许可证

CDDL-1.0

## 相关链接

- [Minecraft Console Client](https://github.com/MCCTeam/Minecraft-Console-Client)
- [MCC 文档](https://mccteam.github.io/)
