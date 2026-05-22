import React, { useEffect, useMemo, useState } from "react";
import { createRoot } from "react-dom/client";
import {
  Activity,
  BarChart3,
  BriefcaseBusiness,
  Clock,
  Database,
  Lock,
  MousePointerClick,
  Settings,
  ShieldCheck,
  TrendingUp,
  WalletCards
} from "lucide-react";
import "./styles.css";

type ViewKey = "trade" | "watchlist" | "market" | "orders" | "rules" | "settings";

type QuoteData = {
  contract_id: string;
  symbol: string;
  last_price: number | string;
  bid_price?: number | string;
  ask_price?: number | string;
  open_price?: number | string;
  high_price?: number | string;
  low_price?: number | string;
  previous_close?: number | string;
  change_percent?: number | string;
  volume?: number | string;
  source_updated_at?: string;
};

type AccountData = {
  account_id: string;
  net_liquidation: number | string;
  cash_balance: number | string;
  buying_power: number | string;
  unrealized_pnl: number | string;
  day_pnl: number | string;
  realized_pnl: number | string;
  currency: string;
};

type PositionData = {
  account_id: string;
  contract_id: string;
  symbol: string;
  asset_class: string;
  quantity: number | string;
  average_cost: number | string;
  market_price: number | string;
  market_value: number | string;
  unrealized_pnl: number | string;
  day_pnl: number | string;
  currency: string;
};

type HoldingRow = {
  contractId: string;
  symbol: string;
  type: "STK" | "ETF";
  qty: number;
  avgCost: number;
  price?: number;
  marketValue?: number;
  unrealizedPnl?: number;
  dayPnl?: number;
  changePercent?: number;
  updatedAt?: string;
};

const orders = [
  { id: "readonly-1", symbol: "WDC", side: "BUY", status: "Filled", mode: "只读", updatedAt: "09:28" },
  { id: "readonly-2", symbol: "IREN", side: "SELL", status: "Submitted", mode: "只读", updatedAt: "09:21" }
];

const logs = [
  "Debug 用户登录页面",
  "读取 mock 账户摘要",
  "交易提交入口保持禁用"
];

const candles = Array.from({ length: 34 }, (_, index) => {
  const height = 34 + ((index * 17) % 92);
  return { height, positive: index % 4 !== 0 };
});

const navItems: Array<{ key: ViewKey; label: string; icon: React.ReactNode }> = [
  { key: "trade", label: "交易", icon: <Activity size={18} /> },
  { key: "watchlist", label: "自选列表", icon: <BriefcaseBusiness size={18} /> },
  { key: "market", label: "行情与板块", icon: <BarChart3 size={18} /> },
  { key: "orders", label: "订单状态", icon: <Clock size={18} /> },
  { key: "rules", label: "交易规则", icon: <TrendingUp size={18} /> },
  { key: "settings", label: "设置", icon: <Settings size={18} /> }
];

function toNumber(value: unknown): number {
  if (value == null || value === "") {
    return 0;
  }
  const parsed = typeof value === "number" ? value : Number(value);
  return Number.isFinite(parsed) ? parsed : 0;
}

function formatUsd(value: number | string | undefined): string {
  const numeric = toNumber(value);
  return `$${numeric.toLocaleString(undefined, { minimumFractionDigits: 2, maximumFractionDigits: 2 })}`;
}

function App() {
  const [loggedIn, setLoggedIn] = useState(false);
  const [loginUser, setLoginUser] = useState("debug");

  if (!loggedIn) {
    return <LoginScreen onLogin={(username) => { setLoginUser(username); setLoggedIn(true); }} />;
  }

  return <Dashboard username={loginUser} />;
}

function LoginScreen(props: { onLogin: (username: string) => void }) {
  const [username, setUsername] = useState("debug");
  const [password, setPassword] = useState("debug");
  const [message, setMessage] = useState("第一阶段 Debug 登录，不连接真实账户密码。");

  async function submit(event: React.FormEvent) {
    event.preventDefault();
    try {
      const response = await fetch("/api/auth/login", { method: "POST" });
      if (!response.ok) {
        throw new Error(`HTTP ${response.status}`);
      }
      setMessage("登录成功，进入交易页。");
      props.onLogin(username);
    } catch {
      setMessage("后端未连接，已使用前端 Debug 模式进入。");
      props.onLogin(username);
    }
  }

  return (
    <main className="loginShell">
      <form className="loginCard" onSubmit={submit}>
        <div className="brandMark large">IS</div>
        <div>
          <p className="eyebrow">IBKR Sheep · Phase 1</p>
          <h1>登录</h1>
        </div>
        <label>
          用户名
          <input value={username} onChange={(event) => setUsername(event.target.value)} />
        </label>
        <label>
          密码
          <input
            type="password"
            value={password}
            onChange={(event) => setPassword(event.target.value)}
          />
        </label>
        <button className="primaryButton" type="submit">
          进入交易页
        </button>
        <p className="hint">{message}</p>
      </form>
    </main>
  );
}

function Dashboard(props: { username: string }) {
  const [activeView, setActiveView] = useState<ViewKey>("trade");
  const currentView = navItems.find((item) => item.key === activeView) ?? navItems[0];
  const { account, accountLoading } = useAccountData();
  const { rows, loading } = useLiveHoldings();

  return (
    <main className="shell">
      <aside className="sidebar">
        <div className="brand">
          <div className="brandMark">IS</div>
          <div>
            <strong>IBKR Sheep</strong>
            <span>{props.username}</span>
          </div>
        </div>
        <nav className="nav">
          {navItems.map((item) => (
            <button
              key={item.key}
              type="button"
              className={`navButton ${item.key === activeView ? "active" : ""}`}
              onClick={() => setActiveView(item.key)}
            >
              {item.icon}
              <span>{item.label}</span>
            </button>
          ))}
        </nav>
      </aside>

      <section className="content">
        <header className="topbar">
          <div>
            <p className="eyebrow">PC Web 优先 · {currentView.label} 页</p>
            <h1>{currentView.label}</h1>
          </div>
          <div className="status">IBKR Paper 占位连接</div>
        </header>

        {activeView === "trade" ? <TradePage rows={rows} loading={loading} account={account} accountLoading={accountLoading} /> : null}
        {activeView === "watchlist" ? <WatchlistPage /> : null}
        {activeView === "market" ? <MarketPage /> : null}
        {activeView === "orders" ? <OrdersPage /> : null}
        {activeView === "rules" ? <RulesPage /> : null}
        {activeView === "settings" ? <SettingsPage /> : null}
      </section>
    </main>
  );
}

function useAccountData() {
  const [account, setAccount] = useState<AccountData | null>(null);
  const [accountLoading, setAccountLoading] = useState(true);

  useEffect(() => {
    let cancelled = false;
    async function load() {
      setAccountLoading(true);
      try {
        const listResp = await fetch("/api/accounts");
        const listJson = await listResp.json();
        const accounts: Array<{ account_id: string }> = listJson?.data ?? [];
        if (accounts.length === 0) return setAccountLoading(false);
        const accountId = accounts[0].account_id;

        const summaryResp = await fetch(`/api/accounts/${accountId}/summary`);
        const summaryJson = await summaryResp.json();
        if (!cancelled) {
          setAccount((summaryJson?.data as AccountData) ?? null);
        }
      } catch {
        // keep previous data
      } finally {
        if (!cancelled) setAccountLoading(false);
      }
    }
    load();
    const timer = window.setInterval(load, 30000);
    return () => { cancelled = true; window.clearInterval(timer); };
  }, []);

  return { account, accountLoading };
}

function useLiveHoldings() {
  const [rows, setRows] = useState<HoldingRow[]>([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    let cancelled = false;

    async function refresh() {
      setLoading(true);
      try {
        const listResp = await fetch("/api/accounts");
        const listJson = await listResp.json();
        const accounts: Array<{ account_id: string }> = listJson?.data ?? [];
        if (accounts.length === 0) return setLoading(false);
        const accountId = accounts[0].account_id;

        const posResp = await fetch(`/api/accounts/${accountId}/positions`);
        const posJson = await posResp.json();
        const positions: PositionData[] = posJson?.data ?? [];

        const nextRows = await Promise.all(
          positions.map(async (pos) => {
            const qty = toNumber(pos.quantity);
            const avgCost = toNumber(pos.average_cost);
            const mktPrice = toNumber(pos.market_price);
            const mktValue = toNumber(pos.market_value);
            const unrealizedPnl = toNumber(pos.unrealized_pnl);
            const dayPnl = toNumber(pos.day_pnl);
            const contractId = pos.contract_id;
            const symbol = pos.symbol;
            const type = pos.asset_class === "ETF" ? "ETF" as const : "STK" as const;

            return {
              contractId,
              symbol,
              type,
              qty,
              avgCost,
              price: mktPrice,
              marketValue: mktValue,
              unrealizedPnl,
              dayPnl,
              changePercent: 0,
            };
          })
        );

        if (!cancelled) {
          setRows(nextRows);
          setLoading(false);
        }
      } catch {
        if (!cancelled) setLoading(false);
      }
    }

    refresh();
    const timer = window.setInterval(refresh, 15000);

    return () => {
      cancelled = true;
      window.clearInterval(timer);
    };
  }, []);

  return { rows, loading };
}

function TradePage(props: { rows: HoldingRow[]; loading: boolean; account: AccountData | null; accountLoading: boolean }) {
  const [selectedSymbol, setSelectedSymbol] = useState<string | null>(null);
  const totalMarketValue = useMemo(
    () => props.rows.reduce((sum, item) => sum + (item.marketValue ?? 0), 0),
    [props.rows]
  );

  const totalUnrealizedPnl = useMemo(
    () => props.rows.reduce((sum, item) => sum + (item.unrealizedPnl ?? 0), 0),
    [props.rows]
  );

  const totalDayPnl = useMemo(
    () => props.rows.reduce((sum, item) => sum + (item.dayPnl ?? 0), 0),
    [props.rows]
  );

  const acc = props.account;
  const pnlSign = totalUnrealizedPnl >= 0 ? "+" : "";
  const daySign = totalDayPnl >= 0 ? "+" : "";

  return (
    <>
      <section className="metricGrid">
        <Metric label="净清算价值" value={acc ? formatUsd(acc.net_liquidation) : "--"} icon={<WalletCards size={18} />} />
        <Metric label="现金余额" value={acc ? formatUsd(acc.cash_balance) : "--"} icon={<Database size={18} />} />
        <Metric label="购买力" value={acc ? formatUsd(acc.buying_power) : "--"} icon={<Activity size={18} />} />
        <Metric label="持仓总盈亏" value={`${pnlSign}${formatUsd(totalUnrealizedPnl)}`} positive={totalUnrealizedPnl >= 0} icon={<BriefcaseBusiness size={18} />} />
        <Metric label="当日盈亏" value={`${daySign}${formatUsd(totalDayPnl)}`} positive={totalDayPnl >= 0} icon={<BarChart3 size={18} />} />
      </section>

      <section className="mainGrid">
        <div className="panel holdingsPanel">
          <div className="panelHeader">
            <div>
              <h2>持仓</h2>
              <p>交易区展示持仓明细，点击某一行后在其下方展开 K 线。</p>
            </div>
            <div className="watchlistMeta">
              <span>{props.loading ? "更新中" : "数量"}</span>
              <strong>
                {props.rows.length}
                {" / "}
                {formatUsd(totalMarketValue)}
              </strong>
            </div>
          </div>

          <div className="holdingsTable">
            <div className="holdingsHead">
              <span>标的</span>
              <span>数量</span>
              <span>价格</span>
              <span>市值</span>
              <span>当日盈亏</span>
              <span>总盈亏</span>
            </div>
            {props.rows.map((item) => {
              const selected = item.symbol === selectedSymbol;
              const dayPnl = item.dayPnl ?? 0;
              const totalPnl = item.unrealizedPnl ?? 0;

              return (
                <React.Fragment key={item.symbol}>
                  <button
                    type="button"
                    className={`holdingsRow ${selected ? "selectedRow" : ""}`}
                    onClick={() => setSelectedSymbol(selected ? null : item.symbol)}
                  >
                    <strong>{item.symbol}</strong>
                    <span>{item.qty}</span>
                    <span>{formatUsd(item.price)}</span>
                    <span>{formatUsd(item.marketValue)}</span>
                    <span className={dayPnl >= 0 ? "positive" : "negative"}>
                      {dayPnl >= 0 ? "+" : ""}{formatUsd(dayPnl)}
                    </span>
                    <span className={totalPnl >= 0 ? "positive" : "negative"}>
                      {totalPnl >= 0 ? "+" : ""}{formatUsd(totalPnl)}
                    </span>
                  </button>

                  {selected ? (
                    <div className="inlineChartPanel">
                      <div className="inlineChartHeader">
                        <div>
                          <strong>{item.symbol} K 线预览</strong>
                          <span>点击其他持仓会切换展开位置。</span>
                        </div>
                        <div className="segmented" aria-label="K 线周期">
                          <button className="selected">1D</button>
                          <button>1W</button>
                          <button>1M</button>
                        </div>
                      </div>
                      <div className="chart" aria-label={`${item.symbol} mock K 线图`}>
                        {candles.map((candle, index) => (
                          <span
                            key={index}
                            className={candle.positive ? "candle up" : "candle down"}
                            style={{ height: `${candle.height}px` }}
                          />
                        ))}
                      </div>
                    </div>
                  ) : null}
                </React.Fragment>
              );
            })}
          </div>
        </div>
      </section>
    </>
  );
}

type WatchItem = {
  symbol: string;
  qty: number;
  addedPrice: number;
};

function loadWatchlist(): WatchItem[] {
  try {
    const raw = localStorage.getItem("ibkr_watchlist");
    if (raw) return JSON.parse(raw) as WatchItem[];
  } catch { /* ignore */ }
  return [];
}

function saveWatchlist(items: WatchItem[]) {
  localStorage.setItem("ibkr_watchlist", JSON.stringify(items));
}

function useWatchlist() {
  const [items, setItems] = useState<WatchItem[]>(loadWatchlist);
  const [prices, setPrices] = useState<Record<string, { last: number; prevClose: number }>>({});
  const [loading, setLoading] = useState(true);

  useEffect(() => { saveWatchlist(items); }, [items]);

  useEffect(() => {
    let cancelled = false;
    async function refresh() {
      if (items.length === 0) { setLoading(false); return; }
      setLoading(true);
      const next: Record<string, { last: number; prevClose: number }> = {};
      for (const item of items) {
        try {
          const resp = await fetch(`/api/market-data/${encodeURIComponent(item.symbol)}/quote?symbol=${item.symbol}`);
          const json = await resp.json();
          const q = json?.data;
          if (q && q.last_price != null) {
            next[item.symbol] = { last: toNumber(q.last_price), prevClose: toNumber(q.previous_close ?? q.last_price) };
          }
        } catch { /* skip */ }
      }
      if (!cancelled) { setPrices(next); setLoading(false); }
    }
    refresh();
    const timer = window.setInterval(refresh, 15000);
    return () => { cancelled = true; window.clearInterval(timer); };
  }, [items]);

  const add = (symbol: string, qty: number) => {
    const sym = symbol.trim().toUpperCase();
    if (!sym || qty <= 0) return;
    if (items.find((i) => i.symbol === sym)) return;
    // snapshot the current price as cost basis
    const current = prices[sym]?.last ?? 0;
    setItems((prev) => [...prev, { symbol: sym, qty, addedPrice: current }]);
  };

  const remove = (symbol: string) => {
    setItems((prev) => prev.filter((i) => i.symbol !== symbol));
  };

  return { items, prices, loading, add, remove };
}

function WatchlistPage() {
  const { items, prices, loading, add, remove } = useWatchlist();
  const [symInput, setSymInput] = useState("");
  const [qtyInput, setQtyInput] = useState("");

  function handleAdd() {
    add(symInput, toNumber(qtyInput));
    setSymInput("");
    setQtyInput("");
  }

  return (
    <section className="fullWidthSection">
      <div className="panel">
        <div className="panelHeader">
          <div>
            <h2>自选列表</h2>
            <p>添加关注的股票，独立于真实持仓。</p>
          </div>
          <div className="watchlistMeta">
            <span>{loading ? "更新中" : "已刷新"}</span>
            <strong>{items.length} 只</strong>
          </div>
        </div>

        <div className="addWatchRow">
          <input
            placeholder="股票代码 (如 AAPL)"
            value={symInput}
            onChange={(e) => setSymInput(e.target.value.toUpperCase())}
            onKeyDown={(e) => { if (e.key === "Enter") handleAdd(); }}
          />
          <input
            placeholder="数量"
            value={qtyInput}
            onChange={(e) => setQtyInput(e.target.value)}
            onKeyDown={(e) => { if (e.key === "Enter") handleAdd(); }}
          />
          <button className="primaryButton small" onClick={handleAdd}>添加</button>
        </div>

        {items.length === 0 ? (
          <div className="emptyState">
            <MousePointerClick size={28} />
            <strong>暂无自选</strong>
            <span>在上方输入股票代码和数量，添加到自选列表。</span>
          </div>
        ) : (
          <div className="watchlistTable">
            <div className="watchlistHead">
              <span>标的</span>
              <span>价格</span>
              <span>数量</span>
              <span>当日盈亏</span>
              <span>总盈亏</span>
              <span></span>
            </div>
            {items.map((item) => {
              const p = prices[item.symbol];
              const price = p?.last ?? 0;
              const prevClose = p?.prevClose ?? price;
              const dayPnl = (price - prevClose) * item.qty;
              const totalPnl = item.addedPrice ? (price - item.addedPrice) * item.qty : 0;
              return (
                <div className="watchlistRow" key={item.symbol}>
                  <strong>{item.symbol}</strong>
                  <span>{price ? formatUsd(price) : "--"}</span>
                  <span>{item.qty}</span>
                  <span className={dayPnl >= 0 ? "positive" : "negative"}>
                    {dayPnl >= 0 ? "+" : ""}{formatUsd(dayPnl)}
                  </span>
                  <span className={totalPnl >= 0 ? "positive" : "negative"}>
                    {totalPnl >= 0 ? "+" : ""}{formatUsd(totalPnl)}
                  </span>
                  <button className="removeBtn" onClick={() => remove(item.symbol)} title="移除">
                    ×
                  </button>
                </div>
              );
            })}
          </div>
        )}
      </div>
    </section>
  );
}

function MarketPage() {
  return (
    <section className="fullWidthSection">
      <div className="panel">
        <div className="panelHeader">
          <div>
            <h2>行情与板块</h2>
            <p>后续这里放行情列表、板块热度和图表入口。</p>
          </div>
        </div>
        <div className="emptyState">
          <MousePointerClick size={28} />
          <strong>行情与板块占位</strong>
          <span>后续在这里放行情列表、板块热度和图表入口。</span>
        </div>
      </div>
    </section>
  );
}

function OrdersPage() {
  return (
    <section className="fullWidthSection">
      <div className="panel">
        <div className="panelHeader">
          <div>
            <h2>订单状态</h2>
            <p>这个页面单独展示订单状态，不出现在交易页。</p>
          </div>
        </div>
        <div className="orderList">
          {orders.map((item) => (
            <div className="orderRow" key={item.id}>
              <span>{item.symbol}</span>
              <span>{item.side}</span>
              <span>{item.status}</span>
              <span>{item.mode}</span>
              <span>{item.updatedAt}</span>
            </div>
          ))}
        </div>
      </div>
    </section>
  );
}

function RulesPage() {
  return (
    <section className="fullWidthSection">
      <div className="panel">
        <div className="panelHeader">
          <div>
            <h2>交易规则</h2>
            <p>规则入口保留，但不会在交易页直接展示。</p>
          </div>
        </div>
        <div className="ruleList">
          <div className="ruleRow">
            <strong>规则 A</strong>
            <span>趋势过滤 · 仅显示信号</span>
            <span className="ruleState">已禁用</span>
          </div>
          <div className="ruleRow">
            <strong>规则 B</strong>
            <span>均线交叉 · 仅显示信号</span>
            <span className="ruleState">已禁用</span>
          </div>
        </div>
      </div>
    </section>
  );
}

function SettingsPage() {
  return (
    <section className="fullWidthSection">
      <div className="panel safetyPanel">
        <div className="panelHeader">
          <div>
            <h2>设置</h2>
            <p>这里后续放环境、权限、日志导出和阶段配置。</p>
          </div>
          <ShieldCheck size={21} />
        </div>
        <div className="disabledActions">
          <button disabled>
            <Lock size={16} /> 交易提交已禁用
          </button>
          <button disabled>
            <Lock size={16} /> 条件单创建已禁用
          </button>
          <button disabled>
            <Lock size={16} /> 自动规则执行已禁用
          </button>
        </div>
      </div>
    </section>
  );
}

function Metric(props: { label: string; value: string; positive?: boolean; icon: React.ReactNode }) {
  return (
    <div className="metric">
      <div className="metricTop">
        <span>{props.label}</span>
        {props.icon}
      </div>
      <strong className={props.positive ? "positive" : ""}>{props.value}</strong>
    </div>
  );
}

createRoot(document.getElementById("root")!).render(
  <React.StrictMode>
    <App />
  </React.StrictMode>
);
