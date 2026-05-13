package candles

import "testing"

func TestAggregatePassThrough(t *testing.T) {
	result := Aggregate(AggregateRequest{
		TargetTimeframe: "1d",
		Candles: []Candle{
			{Symbol: "AAPL", Timeframe: "1d", Open: 1, High: 2, Low: 1, Close: 2, Volume: 100},
		},
	})

	if result.SourceCount != 1 {
		t.Fatalf("expected source count 1, got %d", result.SourceCount)
	}
	if result.TargetTimeframe != "1d" {
		t.Fatalf("expected timeframe 1d, got %s", result.TargetTimeframe)
	}
}

