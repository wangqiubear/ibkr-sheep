package positions

// RawPosition is what Python receives from IBKR — no computed fields.
type RawPosition struct {
	AccountID     string  `json:"account_id"`
	ContractID    string  `json:"contract_id"`
	Symbol        string  `json:"symbol"`
	AssetClass    string  `json:"asset_class"`
	Quantity      float64 `json:"quantity"`
	AverageCost   float64 `json:"average_cost"`
	MarketPrice   float64 `json:"market_price"`
	MarketValue   float64 `json:"market_value"`
	UnrealizedPnl float64 `json:"unrealized_pnl"`
	Currency      string  `json:"currency"`
}

// Quote supplies the previous close needed for day-P&L computation.
type Quote struct {
	Symbol        string  `json:"symbol"`
	PreviousClose float64 `json:"previous_close"`
}

// ComputedPosition adds calculated fields (day P&L) to the raw data.
type ComputedPosition struct {
	AccountID     string  `json:"account_id"`
	ContractID    string  `json:"contract_id"`
	Symbol        string  `json:"symbol"`
	AssetClass    string  `json:"asset_class"`
	Quantity      float64 `json:"quantity"`
	AverageCost   float64 `json:"average_cost"`
	MarketPrice   float64 `json:"market_price"`
	MarketValue   float64 `json:"market_value"`
	UnrealizedPnl float64 `json:"unrealized_pnl"`
	DayPnl        float64 `json:"day_pnl"`
	Currency      string  `json:"currency"`
}

// EnrichRequest is sent by Python to Go.
type EnrichRequest struct {
	Positions []RawPosition `json:"positions"`
	Quotes    []Quote       `json:"quotes"`
}

// EnrichResult is returned by Go to Python.
type EnrichResult struct {
	Positions []ComputedPosition `json:"positions"`
}

// Enrich computes derived fields (day P&L) from raw IBKR data.
func Enrich(req EnrichRequest) EnrichResult {
	prevClose := make(map[string]float64, len(req.Quotes))
	for _, q := range req.Quotes {
		prevClose[q.Symbol] = q.PreviousClose
	}

	out := make([]ComputedPosition, 0, len(req.Positions))
	for _, p := range req.Positions {
		dayPnl := 0.0
		if close, ok := prevClose[p.Symbol]; ok && close != 0 {
			dayPnl = (p.MarketPrice - close) * p.Quantity
		}
		out = append(out, ComputedPosition{
			AccountID:     p.AccountID,
			ContractID:    p.ContractID,
			Symbol:        p.Symbol,
			AssetClass:    p.AssetClass,
			Quantity:      p.Quantity,
			AverageCost:   p.AverageCost,
			MarketPrice:   p.MarketPrice,
			MarketValue:   p.MarketValue,
			UnrealizedPnl: p.UnrealizedPnl,
			DayPnl:        dayPnl,
			Currency:      p.Currency,
		})
	}
	return EnrichResult{Positions: out}
}
