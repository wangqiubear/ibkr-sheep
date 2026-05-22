# Python IBKR Service

职责：

- IBKR 认证和连接状态
- 账户、持仓、行情、K 线、订单状态读取
- 接收 Go 分析结果并通过统一 API 提供给 PC Web
- 第二阶段支持 Paper Trading
- 第三阶段支持真实交易

不允许明文保存 IBKR 凭据。

## 行情接入

`/api/market-data/{contract_id}/candles` 已支持：

- 优先调用 IBKR Web API 历史 K 线接口
- 失败或未配置时回退到本地 mock 数据

### 环境变量

```powershell
IBKR_API_BASE_URL=https://localhost:5000/v1/api
IBKR_API_TIMEOUT_SECONDS=15
ENABLE_MOCK_DATA=false
```

说明：

- `IBKR_API_BASE_URL` 需要指向 IBKR Client Portal Web API 基址
- 如果使用本机网关且证书为自签名证书，服务会对 `localhost` 和 `127.0.0.1` 自动关闭证书校验
- `ENABLE_MOCK_DATA=true` 时会优先使用 mock 数据，适合当前开发阶段

## Run

```powershell
cd backend\python-ibkr
..\..\.venv\Scripts\python.exe -m uvicorn app.main:app --reload --host 127.0.0.1 --port 8000
```

第一阶段交易接口必须保持禁用状态。
