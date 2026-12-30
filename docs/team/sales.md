# 刘炎旭｜行程查询、预订和票务

[团队分工](../../AGENTS.md) · [协作流程](../GitHub协作.md) · [接口字段](../接口文档.md) · [订单模型](../../app/domain/sales/models.py) · [用例目录](../../app/application/sales/)

**首个 PR 建议用 `feat/sales-flight-search`。** 先实现旅客查询和低价日历，给岳宏伟提供一条按价格查票的稳定接口，再接建单和支付。

本域的[请求和响应模型](../../app/schemas/sales/)独立维护。单独运行 `uv run --locked python -m unittest discover -s tests/sales -t .`。

支付渠道使用 [本地模拟](../../app/application/sales/mock_checkout.py)，不接真实网关。接入正式订单和库存后保留单击模拟支付和重复请求保护。

## 开发顺序

1. 接手 [查票、日历和中转](../../app/application/sales/planning.py)。用邹翔提供的航班数据完成时段、价格、同行人数筛选，支持低价推荐、无班日期、同机场中转和最短转机时间。报价使用航班域提供的 quote。
2. 在 [orders.py](../../app/application/sales/orders.py) 实现本人预订、门店代订、列表和详情。调用顾一诚的 ProfileAccess 校验权限，调用 Inventory 复核报价并锁座。以账号和 request_id 唯一约束保证幂等。同一请求号参数变化须拒绝。
3. 在 payments、tickets、seating、boarding、tasks 完成定金、取票凭证、核验出票、尾款、选座、登机牌、乘机登记和行程待办。定金按票价的 20% 向上取整到元。调用胡海涛的 Accounting 记账，确保订单、库存、流水、事件同事务提交。

## 协作边界

- 维护 [OrderOperations](../../app/application/sales/ports.py) 和 [订单仓储](../../app/repositories/sales/)，向胡海涛提供锁单、状态转换和改签新单能力。`aftersales/changes.py` 的 cancel 由胡海涛编排。订单状态通过同一入口写入，保留事件和旧单关联。
- 机场动态由邹翔维护，个人登机牌归本模块。前端对照 [预订](../../public/js/booking.js) 和 [订单](../../public/js/orders.js)。查票与下单对接示例见[联调指南](../联调指南.md)。

## 验收

在 [tests/sales](../../tests/sales/) 记录输入、订单号、库存与流水变化。

- 票价 681 元时，定金 137 元，尾款 544 元。相同请求并发重试只生成一单、扣一座。
- 旧报价不得直接成交。证件、通知或账单不匹配时不收尾款，截止瞬间不得出票。
- 两张有效票同时选择同一座位只有一个成功。改签后旧票不能登机，原座位可再次使用。

## 认领接口清单

以下路径省略 `/api/v1`。最后一列相对于 `app/api/v1/` 和 `app/application/`。清单用于分工，接口当前状态以[手册](../接口文档.md)为准。

| 请求 | 工作内容 | 路由与用例 |
|---|---|---|
| `DELETE /orders/{key}/seats` | 取消选座，机票仍然有效 | `sales/seating.py` |
| `GET /journeys/tasks` | 旅客与门店按处理期限查询行程待办 | `sales/tasks.py` |
| `GET /orders/{key}/boarding-pass` | 查询已选座订单的模拟登机牌 | `sales/boarding.py` |
| `GET /orders/{key}/seats` | 获取本人或经办订单的座位图 | `sales/seating.py` |
| `GET /orders/{key}` | 按现单或原单号查看行程、办理记录和收支 | `sales/orders.py` |
| `GET /orders` | 查询当前账号的有效及历史行程 | `sales/orders.py` |
| `GET /transfers` | 按总票价查同机场一次中转方案，分段购票 | `sales/planning.py` |
| `POST /journeys/calendar` | 生成低价日历，保留无班次和售罄日期 | `sales/planning.py` |
| `POST /journeys/search` | 按时段、价格、同行人数检索直飞班次 | `sales/planning.py` |
| `POST /orders/{key}/board` | 登记乘机 | `sales/tickets.py` |
| `POST /orders/{key}/deposit` | 支付定金，生成取票通知和账单 | `sales/payments.py` |
| `POST /orders/{key}/issue` | 核验证件和凭证，结清尾款并出票 | `sales/tickets.py` |
| `POST /orders` | 手动录入或使用本店档案预订 | `sales/orders.py` |
| `PUT /orders/{key}/seats` | 选座或原子换座 | `sales/seating.py` |
