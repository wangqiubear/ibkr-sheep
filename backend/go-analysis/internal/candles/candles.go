package candles

import "time"

type Candle struct {
	ContractID string    `json:"contract_id"`
	Symbol     string    `json:"symbol"`
	Timeframe  string    `json:"timeframe"`
	Open       float64   `json:"open_price"`
	High       float64   `json:"high_price"`
	Low        float64   `json:"low_price"`
	Close      float64   `json:"close_price"`
	Volume     int64     `json:"volume"`
	Time       time.Time `json:"candle_time"`
}

type AggregateRequest struct {
	TargetTimeframe string   `json:"target_timeframe"`
	Candles         []Candle `json:"candles"`
}

type AggregateResult struct {
	TargetTimeframe string   `json:"target_timeframe"`
	Candles         []Candle `json:"candles"`
	SourceCount     int      `json:"source_count"`
}

func Aggregate(req AggregateRequest) AggregateResult {
	// 第一阶段先保持稳定接口：如果上游已经给出目标周期，直接透传。
	// 后续在这里扩展多周期聚合、缓存、指标计算和高并发读取。
	target := req.TargetTimeframe
	if target == "" && len(req.Candles) > 0 {
		target = req.Candles[0].Timeframe
	}

	return AggregateResult{
		TargetTimeframe: target,
		Candles:         req.Candles,
		SourceCount:     len(req.Candles),
	}
}

