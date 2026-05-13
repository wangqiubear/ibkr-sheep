# Python IBKR Service

职责：

- IBKR 认证和连接状态。
- 账户、持仓、行情、K 线原始数据、订单状态读取。
- 接收 Go 处理后的结果并通过统一 API 提供给 PC Web。
- 第二阶段支持 Paper Trading。
- 第三阶段支持真实交易。

不得保存明文 IBKR 凭据。

## Run

```powershell
cd backend\python-ibkr
..\..\.venv\Scripts\python.exe -m uvicorn app.main:app --reload --host 127.0.0.1 --port 8000
```

第一阶段交易接口必须保持禁用状态。
