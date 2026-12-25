儲存格式：

伺服器資料：

// 屬性計算只取當前值，最大值只受物品裝備影響

cardData

id：
guild_id:
rules: str

attributeData

id:
guild_id:
name: str
default: int
description: str
player: dict[playerID, dict]
```
max: int // 將角色卡數值資料統一直接存到屬性資料中
now: int // 將角色卡數值資料統一直接存到屬性資料中
basic: int // 將角色卡數值資料統一直接存到屬性資料中
```

playerData

id:
name: str
user_id:
guild_id: 
skills: list[dict]
```
name: str
comment: str
effect: str // 主動效果描述
influence: str // 主動效果執行
passiveEffect: str // 被動效果描述
passiveInfluence: str // 被動效果執行
cooldown: int
```
states: list[dict]
```
name: str
comment: str
passiveEffect: str // 被動效果描述
passiveInfluence: str // 被動效果執行
cooldown: int
```
items: list[dict]
```
name: str
comment: str
effect: str // 主動效果描述
influence: str // 主動效果執行
passiveEffect: str // 被動效果描述
passiveInfluence: str // 被動效果執行
durability: int
```
armors: list[dict]
```
name: str
comment: str
effect: str // 主動效果描述
influence: str // 主動效果執行
passiveEffect: str // 被動效果描述
passiveInfluence: str // 被動效果執行
durability: int
```

roleData

id：
name: str
call: str
url: str
user_id:
