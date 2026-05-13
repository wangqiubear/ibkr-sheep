# ibkr-sheep

IBKR Web 项目，当前阶段以 PC 网页版优先。

## Directory Boundaries

- `frontend/`: PC Web 前端。
- `backend/python-ibkr/`: Python IBKR 接口调用与 Web API / 页面展示支撑。
- `backend/go-analysis/`: Go 数据分析、K 线聚合、周期转换、缓存、规则信号。
- `database/schema/`: 可提交的数据库 schema。
- `database/migrations/`: 可提交的 migration。
- `database/local/`: 本地数据库运行数据，不提交 Git。
- `private/`: IBKR 凭据、密钥、规则、快照、备份、日志等本地隐私数据，不提交 Git。
- `scripts/`: 备份、恢复、快照等脚本。
- `docs/`: 项目文档。
- `tests/`: 测试。

## Safety

数据隐私、交易规则、密钥、数据库、快照、备份、日志不得上传 Git。

运行日志统一放到 `private/logs/`，不要在项目根目录创建 `logs/`。

## Development

Python API:

```powershell
cd backend\python-ibkr
python -m venv ..\..\.venv
..\..\.venv\Scripts\python.exe -m pip install -r requirements.txt
..\..\.venv\Scripts\python.exe -m uvicorn app.main:app --reload --host 127.0.0.1 --port 8000
```

Go analysis service:

```powershell
cd backend\go-analysis
go test ./...
go run .\cmd\server
```

Frontend:

```powershell
cd frontend
npm install
npm run dev
```

第一阶段不得接入任何真实下单路径。
