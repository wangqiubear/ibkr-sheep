# Backend

后端分为：

- `python-ibkr/`: IBKR 接口调用、原始数据获取、Web API / 页面展示支撑。
- `go-analysis/`: 所有需要分析、聚合、计算的数据处理。
- `shared/`: 共享接口契约、错误码、schema 草稿等。

前端只调用业务后端 API，不直接调用 IBKR，也不直接调用 Go 服务。

