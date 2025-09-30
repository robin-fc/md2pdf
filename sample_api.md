# meet48-game-platform

Base URLs: http://192.168.2.9:1080/meet48-game

## Authentication

header参数

Authentication 格式Bearer {{token}} 其中游戏请求token为queick sdk注册及登录返回的token；平台请求为平台接口返回的token。

game-id 游戏id 插鱼1001

quick-uid quick sdk的用户id

## 资产模块

### `GET` 查询用户资产列表

`GET /api/account/balance`

查询用户资产列表

#### 请求参数

| 名称 | 位置 | 类型 | 必选 | 说明 |
|------|------|------|------| ---- |
| game-id | header | string | 是 | 游戏id |
| quick-uid | header | string | 是 | quick sdk 用户id |
| Authorization | header | string | 否 | none |

#### 返回示例

**200** Response

```json
{
  "currencies": [
    {
      "coinCode": "",
      "chainCode": "",
      "coinName": "",
      "coinImage": "",
      "withdrawAvailable": 0,
      "available": 0
    }
  ]
}
```