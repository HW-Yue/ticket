# 邹翔｜航空资源、排班与库存

[团队分工](../../AGENTS.md) · [协作流程](../GitHub协作.md) · [接口字段](../接口文档.md) · [航班领域](../../app/domain/aviation/) · [用例目录](../../app/application/aviation/)

**首个 PR 建议用 `feat/aviation-flight-store`。** 让航司发布一个次日班次后，旅客和旅行社都能查到同一条记录。不要先把整个机队系统做完才交付查票数据。

本域的[请求和响应模型](../../app/schemas/aviation/)独立维护。单独运行 `uv run --locked python -m unittest discover -s tests/aviation -t .`。

## 开发顺序

1. 在 [flights.py](../../app/application/aviation/flights.py) 实现发布、详情、调整和删除。API 在 [同名路由](../../app/api/v1/aviation/flights.py)。实现 FlightRepository，将 [预览依赖](../../app/api/v1/aviation/deps.py) 替换为真实仓储，移除固定的成交版本和可售状态。主键使用班次 ID，避免同号跨日共享库存。
2. 实现 [Inventory](../../app/application/aviation/ports.py) 的 lock_flights、hold、issue、release。给刘炎旭提供可售班次、最新报价和锁座能力，给胡海涛提供停航、释放与换班库存能力。报价变化返回冲突，原成交价不得跟随调价改变。
3. 在 routes、resources、dispatch、boarding 中完成航线、批量排班、机场、机队、维修、派机和机场进出港。排班按日期和星期筛选，跨夜航班按落地日期归入到达明细。机型容量、周转时间、维修窗口都要检查。

## 协作边界

- 维护 [领域仓储协议](../../app/domain/aviation/repository.py)、[仓储实现](../../app/repositories/aviation/) 和 `migrations/aviation/`。主要请求模型为 flights.py、operations.py。对照 [航班页面](../../public/js/flights.js) 和 [排班页面](../../public/js/routes.js)。
- 刘炎旭在 sales/planning.py 处理查票和中转，通过 FlightCatalog 读取航班。提前约定下游需要的到达时间、余座和报价字段。胡海涛负责航班取消后的订单安置。
- 库存始终满足可售数 + 锁定数 + 已售数 = 容量。多个班次按 ID 升序加锁，禁止在库存仓储内单独提交。

## 验收

在 [tests/aviation](../../tests/aviation/) 增加测试。PR 附班次 ID、操作前后库存和失败结果。

- 同一航班号连续两天各一座，预订第一天后第二天仍可售。
- 同一末座收到 20 个不同请求，只有一单成功。锁座后故意让订单写入失败，库存恢复。
- 整批排班有一条冲突时不留下半批数据。已有选座时缩容不得使座号失效。

## 认领接口清单

以下路径省略 `/api/v1`。最后一列相对于 `app/api/v1/` 和 `app/application/`。清单用于分工，接口当前状态以[手册](../接口文档.md)为准。

| 请求 | 工作内容 | 路由与用例 |
|---|---|---|
| `DELETE /aircraft/{key}/maintenance/{window}` | 撤销尚未开始的维护计划 | `aviation/resources.py` |
| `DELETE /aircraft/{key}` | 删除未使用的飞机档案 | `aviation/resources.py` |
| `DELETE /airports/{key}` | 删除无执飞记录的机场 | `aviation/resources.py` |
| `DELETE /flights/{key}/dispatch` | 撤销尚未选座的执飞安排 | `aviation/dispatch.py` |
| `DELETE /flights/{key}` | 删除无订单记录的未来班次 | `aviation/flights.py` |
| `DELETE /routes/{key}` | 删除模板，保留已发布班次 | `aviation/routes.py` |
| `GET /aircraft/{key}/maintenance` | 查看飞机维护日历 | `aviation/resources.py` |
| `GET /aircraft/{key}` | 查看单架飞机的参数 | `aviation/resources.py` |
| `GET /aircraft` | 按机型或启用状态筛选机队 | `aviation/resources.py` |
| `GET /airports/{key}/board` | 按机场当地教学日期查询计划进出港动态 | `aviation/boarding.py` |
| `GET /airports/{key}` | 获取机场档案与当前版本 | `aviation/resources.py` |
| `GET /airports` | 按城市和启用状态查找机场 | `aviation/resources.py` |
| `GET /dispatches` | 按飞机、起飞日或起降机场查任务 | `aviation/dispatch.py` |
| `GET /flights/{key}/aircraft` | 列出可派飞机和不可用原因 | `aviation/dispatch.py` |
| `GET /flights/{key}/dispatch` | 查看实际机场、航站楼和登机口 | `aviation/dispatch.py` |
| `GET /flights/{key}` | 查询班次详情 | `aviation/flights.py` |
| `GET /flights` | 查询班次、库存和可执行操作 | `aviation/flights.py` |
| `GET /routes/{key}` | 查看航线模板 | `aviation/routes.py` |
| `GET /routes` | 查询航线模板和已排班数量 | `aviation/routes.py` |
| `POST /aircraft/{key}/maintenance` | 预约维护并检查执飞冲突 | `aviation/resources.py` |
| `POST /aircraft` | 登记飞机、座位布局和周转时间 | `aviation/resources.py` |
| `POST /airports` | 登记机场及最短转机时间 | `aviation/resources.py` |
| `POST /flights/{key}/adjust` | 调价调座并保留原订单成交价 | `aviation/flights.py` |
| `POST /flights/{key}/dispatch` | 分配执飞飞机和登机口 | `aviation/dispatch.py` |
| `POST /flights` | 发布单个班次 | `aviation/flights.py` |
| `POST /routes/{key}/schedule` | 按日期区间和星期批量发布班次 | `aviation/routes.py` |
| `POST /routes` | 新建航线模板 | `aviation/routes.py` |
| `PUT /aircraft/{key}` | 修订机队档案或停止调度 | `aviation/resources.py` |
| `PUT /airports/{key}` | 更新机场信息或停用机场 | `aviation/resources.py` |
| `PUT /flights/{key}` | 修改未产生订单的班次 | `aviation/flights.py` |
| `PUT /routes/{key}` | 修改或停用模板，不改变已发布班次 | `aviation/routes.py` |
