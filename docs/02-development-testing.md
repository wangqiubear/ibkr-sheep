# IBKR 接口对接 Web 项目开发和测试文档

版本：v0.9  
日期：2026-05-14  
阶段：模块化开发与进度跟踪

## 1. 文档目标

本文档用于指导当前 Web 项目的开发、测试和交付。当前开发以 PC 网页版优先，后续再考虑手机 App。

本文档重点约定：

- 服务边界
- 工程结构
- API 初稿
- 数据对象
- 安全实现
- 测试策略
- 当前开发进度
- 下一步任务

## 1.1 上下文恢复规则

由于 Codex token 额度和上下文长度有限，后续开发不得默认扫描整个项目代码。

每次重新打开项目、清空上下文或恢复开发时，只需要读取以下文档中的任意两份或三份即可继续：

1. `docs/01-requirements-design.md`
2. `docs/02-development-testing.md`
3. `docs/04-project-progress.md`

恢复顺序建议如下：

1. 先读需求文档确认阶段边界和禁止事项。
2. 再读本文档确认技术边界、当前进度和下一步任务。
3. 再读进度文档确认最近一次已完成内容和页面状态。
4. 只有当当前任务明确需要时，才读取对应模块文件。
5. 不扫描 `private/`、`database/local/`、真实 `.env`、日志、快照、备份或任何隐私数据目录。

## 1.2 模块化开发规则

三个阶段均采用小模块逐步开发，不再一次性开发完整阶段。

每次开发任务应满足：

- 只选择一个明确模块，例如登录页、账户摘要接口、持仓接口、K 线聚合、日志记录、快照备份等。
- 开发前只读取该模块相关文件和文档。
- 开发后同步更新 `docs/02-development-testing.md` 和 `docs/04-project-progress.md`。
- 涉及安全、交易、隐私数据、数据库迁移、配置文件时，必须额外更新风险说明。
- 第一阶段不得引入任何真实下单路径。
- 交易规则、交易额度、IBKR 凭据、数据库、私密数据、日志、快照和备份不得上传 Git。

## 1.3 当前代码状态摘要

当前代码状态用于给后续上下文恢复提供最小事实，不替代代码审查。

- 已建立项目目录边界：`frontend/`、`backend/python-ibkr/`、`backend/go-analysis/`、`database/`、`private/`、`scripts/`、`tests/`、`docs/`。
- 已建立 `.gitignore`，用于排除 `.env`、本地数据库、隐私数据、日志、快照、备份、缓存和依赖目录。
- 已建立 Python FastAPI 后端骨架，当前提供 debug/mock 信息展示接口和禁用交易接口。
- 已建立 Go Analysis 服务骨架，当前提供 K 线聚合占位接口和基础测试。
- 已建立 React + Vite 前端骨架。
- 已建立 debug 登录页。
- 第一阶段页面中文显示已修复为可读文案。
- 当前前端页面结构为：第一层账户摘要，第二层持仓与点击后显示的 K 线预览，第三层订单状态，阶段边界位于页面最底部。
- 当前所有交易提交、撤单、条件单创建、自动规则执行均保持禁用。
- 当前前端本地开发端口为 `5175`，后端端口为 `8000`。
- 当前登录为 debug/mock 登录，用户名 `debug`，密码 `debug`。

## 2. 开发阶段

### 2.1 第一阶段：IBKR 对接与信息显示

第一阶段只做信息展示，不执行交易。

目标：

- 对接 IBKR
- 展示账户、持仓、行情、股价、K 线图、订单状态
- 支持用户操作日志、账户信息变动日志、交易变动日志
- 交易、条件单、自动规则只保留接口和页面入口
- 确认不存在任何真实下单路径

### 2.2 第二阶段：交易模块与模拟交易试运行

第二阶段设计交易模块，但不用于真实交易。

目标：

- 支持 Paper Trading 手动交易
- 支持模拟交易
- 支持订单预览、提交、撤单和状态同步
- 支持事件驱动条件单
- 支持规则信号展示，但不执行自动买卖
- 完成 Paper Trading 对账

### 2.3 第三阶段：真实交易开放

第三阶段在交易模式成熟后开放真实交易，并保留模拟交易。

目标：

- 开放真实交易
- 保留 Paper Trading 和模拟交易
- 完成登录安全、风控底线、真实交易启用闸门
- 支持特权用户真实交易规则
- 自动规则交易必须等交易模式成熟后再启用

## 3. 技术架构

```text
PC Web 前端 / 未来 App
        |
        v
业务后端 API
        |
        +-- Auth / Session
        +-- Account
        +-- Position
        +-- Market Data
        +-- Order Status
        +-- Audit / Change Logs
        +-- Local Data / Snapshot / Backup
        +-- Risk
        |
        +-- Python IBKR Service
        |       +-- IBKR 认证
        |       +-- 原始数据获取
        |       +-- Web API / 页面展示支撑
        |       +-- 第二阶段 Paper Trading
        |       +-- 第三阶段真实交易
        |
        +-- Go Analysis Service
                +-- K 线聚合 / 周期转换 / 缓存
                +-- 股价分析
                +-- 板块分析
                +-- 规则信号
                +-- 事件处理
```

## 4. 服务职责

### 4.1 Web 前端

- 当前优先 PC 网页版
- 展示账户、持仓、行情、股价、K 线图、订单状态和日志
- 第一阶段交易、条件单、规则交易入口必须为禁用或占位
- 前端只调用业务后端 API
- 前端不得直接调用 IBKR
- 前端不得直接调用 Go 服务

### 4.2 业务后端

- 对外提供统一 API
- 管理用户、权限、会话
- 管理本地数据库
- 管理日志、快照、备份、恢复
- 协调 Python IBKR Service 和 Go Analysis Service
- 执行阶段开关、权限检查和安全检查

### 4.3 Python IBKR Service

- IBKR 认证和连接状态
- 账户读取
- 持仓读取
- 行情、股价、K 线原始数据读取
- 订单状态读取
- 接收 Go 处理后的结果，并通过统一 API 提供给 PC Web
- 第二阶段支持 Paper Trading
- 第三阶段支持真实交易

### 4.4 Go Analysis Service

- K 线聚合
- K 线周期转换
- K 线缓存和并发读取
- 股价分析
- 板块分析
- 条件单和自动规则所需事件处理
- 规则信号计算

Go 不直接承担 IBKR 连接职责，也不直接向前端提供页面 API。

## 5. 技术选型建议

### 5.1 前端

- React + Vite
- 视觉方向偏 iOS
- 默认浅色主题，后续预留深色模式
- 第一阶段重点是可读性、状态清晰和占位边界明确

### 5.2 后端

- 第一阶段优先 FastAPI
- Python 负责 IBKR 接口对接和统一 Web API
- Go 第一阶段至少实现 K 线处理模块

### 5.3 数据库

- 第一阶段可使用本地 SQLite
- 后续可迁移到本地 PostgreSQL
- 所有用户数据库均保存在本地

### 5.4 环境

- Debug：开发阶段
- Release：交付后
- Debug 与 Release 配置必须分离
- 真实 `.env` 文件不得上传 Git

## 6. 当前开发进度

### 6.1 总体状态

当前处于第一阶段早期开发，项目骨架已经完成，前端信息展示页面已进入可继续迭代的状态。

已完成：

- 项目目录边界已建立
- Git 忽略规则已建立
- Python IBKR 服务骨架已建立
- Go Analysis 服务骨架已建立
- React + Vite 前端骨架已建立
- Debug 登录页已建立
- 第一阶段账户摘要已显示：净清算价值、现金余额、购买力、持仓总盈亏、当日盈亏
- 第二层已显示当前持仓，并支持点击持仓后显示对应 K 线预览
- 第三层已显示订单状态
- 阶段边界已放在页面最底部
- 交易、条件单、自动规则接口已保留但禁用
- 前端已增加 Vite `/api` 代理

未完成：

- 尚未接入真实 IBKR
- 尚未建立本地数据库 schema 和 migration
- 尚未实现真实账户摘要读取
- 尚未实现真实持仓读取
- 尚未实现真实行情读取
- 尚未实现真实 K 线数据流和 Go 聚合处理
- 尚未实现日志持久化
- 尚未实现加密快照和备份
- 尚未实现对账机制
- 尚未完成第一阶段安全验收

### 6.2 第一阶段模块进度

| 模块 | 状态 | 说明 |
| --- | --- | --- |
| 项目目录与边界 | 已完成初稿 | 已区分前端、Python 后端、Go 服务、数据库、隐私数据、脚本和测试目录。 |
| Git 忽略规则 | 已完成初稿 | 隐私数据、数据库、本地配置、日志、快照、备份、依赖和缓存不得上传。 |
| 前端登录页 | 已完成初稿 | 当前为 debug/mock 登录。 |
| 前端中文显示 | 已完成初稿 | 页面中文文案已恢复可读。 |
| 前端信息展示 Dashboard | 已完成初稿 | 当前展示账户摘要、持仓、点击后显示的 K 线预览、订单状态、会话日志和禁用交易入口。 |
| 前端 mock 数据管理 | 待整理 | 当前 mock 数据仍散落在页面组件中。 |
| Python FastAPI 骨架 | 已完成初稿 | 已提供 health、auth、ibkr、accounts、market-data、orders 等路由骨架。 |
| Python IBKR 真实连接 | 未开始 | 后续单独作为小模块开发。 |
| Go Analysis 骨架 | 已完成初稿 | 已提供健康检查和 K 线聚合接口占位。 |
| Go K 线聚合 | 未完成 | 当前为透传逻辑，需接入真实数据结构、周期转换和缓存。 |
| 本地数据库 | 未开始 | 需要先设计 schema，再实现 migration。 |
| 本地加密 | 未开始 | 需要评估 SQLCipher 或字段级加密。 |
| 日志记录 | 未开始 | 需要区分 debug 日志、用户操作日志、账户变动日志和交易变动日志。 |
| 快照与备份 | 未开始 | 必须加密，且不得上传 Git。 |
| 对账机制 | 未开始 | 第一阶段需要实现账户、持仓、订单状态读取对账。 |
| 第一阶段无真实下单验证 | 进行中 | 当前接口层保持禁用，后续每次涉及订单模块都必须复核。 |

## 7. API 初稿

```text
POST   /api/auth/login
POST   /api/auth/logout

GET    /api/ibkr/status
POST   /api/ibkr/reconnect

GET    /api/accounts
GET    /api/accounts/{account_id}/summary
GET    /api/accounts/{account_id}/change-logs

GET    /api/accounts/{account_id}/positions
GET    /api/accounts/{account_id}/positions/{contract_id}

GET    /api/contracts/search
GET    /api/market-data/{contract_id}/quote
GET    /api/market-data/{contract_id}/candles

GET    /api/orders
GET    /api/orders/{order_id}
GET    /api/trade-change-logs

POST   /api/orders/preview
POST   /api/orders
POST   /api/orders/{order_id}/cancel

GET    /api/conditional-orders
POST   /api/conditional-orders

GET    /api/rules
GET    /api/rules/{rule_id}/signals

GET    /api/audit-logs
GET    /api/settings
PATCH  /api/settings
```

### 7.1 第一阶段 API 边界

- 第一阶段不得存在任何可执行下单路径
- 交易提交、撤单、条件单创建接口必须返回未启用、未实现或只读状态
- Release 环境交易提交能力默认关闭

## 8. 测试策略

### 8.1 第一阶段测试

- 登录
- IBKR 连接状态
- 账户读取
- 持仓读取
- 行情读取
- Go K 线处理
- K 线预览显示逻辑
- 订单状态只读显示
- 日志脱敏
- 确认不存在真实下单路径

### 8.2 第二阶段测试

- Paper Trading 订单预览
- Paper Trading 下单
- Paper Trading 撤单
- 模拟交易
- 条件单事件驱动
- Paper Trading 对账

### 8.3 第三阶段测试

- 真实交易开关
- 风控底线
- 二次确认
- 小金额或 1 股真实交易
- 真实交易对账
- Release 安全检查

## 9. 下一步任务

后续每次开发只选择一个小任务推进。建议顺序如下：

1. 将 mock 数据集中到统一 mock 服务或 fixture，避免散落在页面组件中。
2. 建立第一阶段本地数据库 schema 初稿。
3. 实现 Python 后端账户摘要 mock/API 到前端真实调用链。
4. 实现 Python 后端持仓 mock/API 到前端真实调用链。
5. 实现行情 quote mock/API 到前端真实调用链。
6. 实现 Go K 线聚合的真实数据结构、周期参数和基础缓存。
7. 实现 Python 调用 Go K 线服务，再由前端展示。
8. 实现 debug 用户操作日志记录。
9. 实现本地加密快照和备份脚本。
10. 实现第一阶段对账机制。
11. 接入真实 IBKR 连接状态读取。
12. 接入真实 IBKR 账户、持仓、行情和 K 线读取。
13. 执行第一阶段无真实下单路径安全检查。

当前推荐下一步：先处理 `mock 数据集中管理`，因为页面结构已稳定，下一步应降低页面扩展和后续 API 接入的维护成本。

## 10. 开发后动作

每次完成小模块后：

- 运行与当前模块相关的最小测试
- 更新 `docs/02-development-testing.md`
- 更新 `docs/04-project-progress.md`
- 在回复中说明本次修改文件、验证结果和剩余风险

## 11. 最小恢复提示词

如果重新打开 Codex 或清空上下文，可直接发送：

```text
请先读取 docs/01-requirements-design.md、docs/02-development-testing.md、docs/04-project-progress.md 中的任意两份或三份，根据文档继续上次内容。除非当前任务明确需要，不要扫描整个项目代码，也不要读取 private、database/local、真实 .env、日志、快照或备份目录。
```
