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
max: list[int]
now: list[int]
basic: list[int]

playerData

id:
name: str
user_id:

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

// 耐久為可累積承受的傷害總量與造成的傷害總量最大值

狀態格式（字串）：

// 狀態賦予後若來源非自身則該來源的數值自動轉為固定值不再受其影響

回合開始時：「影響」
回合結束時：「影響」

影響格式（字串）：

「受影響目標的屬性」+=「影響來源的屬性」;
「受影響目標的屬性」-=「影響來源的屬性」;
賦予狀態(「字串」,「狀態」)