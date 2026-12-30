# 胡海涛｜售后、财务与运营统计

[团队分工](../../AGENTS.md) · [协作流程](../GitHub协作.md) · [接口字段](../接口文档.md) · [售后领域](../../app/domain/aftersales/) · [用例目录](../../app/application/aftersales/)

**首个 PR 建议用 `feat/aftersales-ledger`。** 先交付收支记账和余额查询，让刘炎旭可以联调定金与尾款。后续分开提交撤销、停航、退改签及报表。

本域的[请求和响应模型](../../app/schemas/aftersales/)独立维护。单独运行 `uv run --locked python -m unittest discover -s tests/aftersales -t .`。

## 开发顺序

1. 实现 [Accounting](../../app/application/aftersales/ports.py) 的 record 和 chain_balance。流水只追加，收款为正、退款为负、零表示无差额。重复请求不得重复入账，改签按前序订单累计到账净额。
2. 接手 [aftersales/changes.py 的 cancel](../../app/application/aftersales/changes.py)。未付款撤销与超时释放只能成功一次。[定时任务](../../app/tasks/aftersales/) 扫描逾期未取票订单并生成待退款记录。停航先核对受影响清单，再关闭未付单、冻结已付凭证，提供免费换班或退款。
3. 实现 alternatives 和 changes，试算与正式操作共用价格规则。定金单按新价结转并退回超额部分，已出票订单结清差价，停航免费换班保留成交价。新旧单关联可查。
4. 在 finance、reports、analytics 中处理退款、财务流水、清单、核账和渠道分析。区分记账日和起飞日，取消班次不计客座率，分母为零时按接口契约返回空值。

## 协作边界

- 维护 [售后路由](../../app/api/v1/aftersales/)、[财务仓储](../../app/repositories/aftersales/) 和 `migrations/aftersales/`。support、announcements 和对应的工单、公告、消息模型归顾一诚。
- 通过邹翔的 Inventory 锁班次、释放和占座，通过刘炎旭的 OrderOperations 锁单并转换状态。与顾一诚约定停航和退款事件。对照 [订单页](../../public/js/orders.js)、[流水页](../../public/js/ledger.js)、[统计页](../../public/js/reports.js)。

## 验收

在 [tests/aftersales](../../tests/aftersales/) 覆盖以下场景，PR 附改签前后的订单号和资金明细。

- 680 元机票已收 136 元定金，改至 100 元退 36 元。已出票改至 800 元补 120 元，停航免费换班不补差。
- 满座改签失败保留原单、原票、库存和款项。双向改签无重复扣座。
- 退款与免费换班并发只有一方成功。重复扫描不多释放座位，全额退款后订单链净收款为零。

## 认领接口清单

以下路径省略 `/api/v1`。最后一列相对于 `app/api/v1/` 和 `app/application/`。清单用于分工，接口当前状态以[手册](../接口文档.md)为准。

| 请求 | 工作内容 | 路由与用例 |
|---|---|---|
| `GET /agency/cash` | 门店查看本店代订收支 | `aftersales/analytics.py` |
| `GET /agency/metrics` | 按起飞日期汇总本店订单 | `aftersales/analytics.py` |
| `GET /agency/refunds` | 本店应退款清单 | `aftersales/analytics.py` |
| `GET /flights/{key}/inventory` | 按实际订单数量复算单班库存 | `aftersales/analytics.py` |
| `GET /flights/{key}/manifest` | 按座号生成柜台旅客清单及未登机人数 | `aftersales/analytics.py` |
| `GET /ledger` | 按记账日期、收支类型、渠道和订单号查询流水 | `aftersales/finance.py` |
| `GET /orders/{key}/alternatives` | 改签前试算各班次的补款、退差和尾款 | `aftersales/alternatives.py` |
| `GET /orders/{key}/settlement` | 从任一订单号追踪整条改签链的资金结转 | `aftersales/analytics.py` |
| `GET /reports/activities` | 按经办账号、班次或状态追踪办理记录 | `aftersales/analytics.py` |
| `GET /reports/cash` | 按记账日期、渠道、业务类型或航线汇总收支 | `aftersales/analytics.py` |
| `GET /reports/channels` | 比较渠道的成交、乘机及应退款情况 | `aftersales/analytics.py` |
| `GET /reports/daily` | 刷新当日各班次预订、出票和乘机快照 | `aftersales/reports.py` |
| `GET /reports/reconciliation` | 全库只读核对订单、流水、凭证、库存与座位 | `aftersales/analytics.py` |
| `GET /reports/refunds` | 按等待时长查看航班取消及逾期退款待办 | `aftersales/analytics.py` |
| `GET /reports/routes` | 按起飞日计算航线占座率和实际客座率 | `aftersales/analytics.py` |
| `POST /flights/{key}/cancel` | 取消班次，处理受影响订单 | `aftersales/disruptions.py` |
| `POST /orders/{key}/cancel` | 取消未付款预订并释放座位 | `aftersales/changes.py` |
| `POST /orders/{key}/change/{target}` | 同航线改签或航班取消后免费换班 | `aftersales/changes.py` |
| `POST /orders/{key}/refund` | 退回取消或逾期的已收款 | `aftersales/finance.py` |
