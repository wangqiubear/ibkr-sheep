package main

import (
	"encoding/json"
	"log"
	"net/http"
	"os"
	"time"

	"ibkr-sheep/go-analysis/internal/candles"
	"ibkr-sheep/go-analysis/internal/positions"
)

func main() {
	mux := http.NewServeMux()

	mux.HandleFunc("/health", func(w http.ResponseWriter, r *http.Request) {
		writeJSON(w, http.StatusOK, map[string]any{
			"success": true,
			"data": map[string]any{
				"service": "go-analysis",
				"phase":   "phase-1-candle-processing",
			},
		})
	})

	mux.HandleFunc("/api/analysis/candles/aggregate", func(w http.ResponseWriter, r *http.Request) {
		if r.Method != http.MethodPost {
			writeJSON(w, http.StatusMethodNotAllowed, errorBody("METHOD_NOT_ALLOWED", "只支持 POST。"))
			return
		}

		var req candles.AggregateRequest
		if err := json.NewDecoder(r.Body).Decode(&req); err != nil {
			writeJSON(w, http.StatusBadRequest, errorBody("BAD_REQUEST", "请求体不是合法 JSON。"))
			return
		}

		result := candles.Aggregate(req)
		writeJSON(w, http.StatusOK, map[string]any{"success": true, "data": result})
	})

	mux.HandleFunc("/api/analysis/positions/pnl", func(w http.ResponseWriter, r *http.Request) {
		if r.Method != http.MethodPost {
			writeJSON(w, http.StatusMethodNotAllowed, errorBody("METHOD_NOT_ALLOWED", "只支持 POST。"))
			return
		}

		var req positions.EnrichRequest
		if err := json.NewDecoder(r.Body).Decode(&req); err != nil {
			writeJSON(w, http.StatusBadRequest, errorBody("BAD_REQUEST", "请求体不是合法 JSON。"))
			return
		}

		result := positions.Enrich(req)
		writeJSON(w, http.StatusOK, map[string]any{"success": true, "data": result})
	})

	addr := getenv("GO_ANALYSIS_ADDR", "127.0.0.1:8010")
	server := &http.Server{
		Addr:              addr,
		Handler:           mux,
		ReadHeaderTimeout: 5 * time.Second,
	}

	log.Printf("go-analysis listening on %s", addr)
	if err := server.ListenAndServe(); err != nil {
		log.Fatal(err)
	}
}

func getenv(key, fallback string) string {
	if value := os.Getenv(key); value != "" {
		return value
	}
	return fallback
}

func errorBody(code, message string) map[string]any {
	return map[string]any{
		"success": false,
		"error": map[string]string{
			"code":    code,
			"message": message,
		},
	}
}

func writeJSON(w http.ResponseWriter, status int, body any) {
	w.Header().Set("Content-Type", "application/json; charset=utf-8")
	w.WriteHeader(status)
	_ = json.NewEncoder(w).Encode(body)
}

