# Go Analysis Service

职责：

- K 线聚合、周期转换、缓存、高并发读取。
- 股价分析。
- 板块分析。
- 条件单和自动规则所需事件处理。
- 规则信号计算。

Go 不直接承担 IBKR 连接职责，不直接面向前端提供页面 API。

## Run

```powershell
cd backend\go-analysis
go test ./...
go run .\cmd\server
```
