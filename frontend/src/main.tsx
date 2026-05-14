import React, { useState } from "react";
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
  WalletCards
} from "lucide-react";
import "./styles.css";

const account = {
  id: "DU0000000",
  net: "$100,000.00",
  cash: "$25,000.00",
  buyingPower: "$50,000.00",
  pnl: "+$123.45",
  unrealized: "+$456.78",
  updatedAt: "2026-05-14 09:30"
};

const positions = [
  { symbol: "AAPL", type: "STK", qty: 10, price: "$191.12", value: "$1,911.20", pnl: "+$59.20" },
  { symbol: "SPY", type: "ETF", qty: 5, price: "$522.40", value: "$2,612.00", pnl: "+$62.00" }
];

const orders = [
  { id: "readonly-1", symbol: "AAPL", side: "BUY", status: "Filled", mode: "只读", updatedAt: "09:28" },
  { id: "readonly-2", symbol: "SPY", side: "SELL", status: "Submitted", mode: "只读", updatedAt: "09:21" }
];

const logs = [
  "Debug 用户登录页面",
  "读取 mock 账户摘要",
  "交易提交入口保持禁用"
];

const candles = Array.from({ length: 34 }, (_, index) => {
  const height = 34 + ((index * 17) % 92);
  const positive = index % 4 !== 0;
  return { height, positive };
});

function App() {
  const [loggedIn, setLoggedIn] = useState(false);

  if (!loggedIn) {
    return <LoginScreen onLogin={() => setLoggedIn(true)} />;
  }

  return <Dashboard />;
}

function LoginScreen(props: { onLogin: () => void }) {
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
      setMessage("登录成功，进入信息展示面板。");
      props.onLogin();
    } catch {
      setMessage("后端未连接，已使用前端 Debug 模式进入。");
      props.onLogin();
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
        <button className="primaryButton" type="submit">进入控制台</button>
        <p className="hint">{message}</p>
      </form>
    </main>
  );
}

function Dashboard() {
  const [selectedSymbol, setSelectedSymbol] = useState<string | null>(null);
  const selectedPosition = positions.find((item) => item.symbol === selectedSymbol) ?? null;

  return (
    <main className="shell">
      <aside className="sidebar">
        <div className="brand">
          <div className="brandMark">IS</div>
          <div>
            <strong>IBKR Sheep</strong>
            <span>Debug / Phase 1</span>
          </div>
        </div>
        <nav className="nav">
          <a className="active"><Activity size={18} /> 控制台</a>
          <a><BriefcaseBusiness size={18} /> 持仓</a>
          <a><BarChart3 size={18} /> 行情与 K 线</a>
          <a><Clock size={18} /> 订单状态</a>
          <a><Settings size={18} /> 设置</a>
        </nav>
      </aside>

      <section className="content">
        <header className="topbar">
          <div>
            <p className="eyebrow">PC Web 优先 · 信息展示阶段</p>
            <h1>账户信息展示</h1>
          </div>
          <div className="status">IBKR Paper 占位连接</div>
        </header>

        <section className="metricGrid">
          <Metric label="净清算价值" value={account.net} icon={<WalletCards size={18} />} />
          <Metric label="现金余额" value={account.cash} icon={<Database size={18} />} />
          <Metric label="购买力" value={account.buyingPower} icon={<Activity size={18} />} />
          <Metric label="持仓总盈亏" value={account.unrealized} positive icon={<BriefcaseBusiness size={18} />} />
          <Metric label="当日盈亏" value={account.pnl} positive icon={<BarChart3 size={18} />} />
        </section>

        <section className="mainGrid">
          <div className="panel">
            <div className="panelHeader">
              <div>
                <h2>当前持仓</h2>
                <p>点击任意持仓后，在右侧查看对应 K 线预览</p>
              </div>
            </div>
            <table className="positionsTable">
              <thead>
                <tr>
                  <th>代码</th>
                  <th>类型</th>
                  <th>数量</th>
                  <th>价格</th>
                  <th>市值</th>
                  <th>未实现盈亏</th>
                </tr>
              </thead>
              <tbody>
                {positions.map((item) => (
                  <tr
                    key={item.symbol}
                    className={item.symbol === selectedSymbol ? "selectedRow" : ""}
                    onClick={() => setSelectedSymbol(item.symbol)}
                  >
                    <td>{item.symbol}</td>
                    <td>{item.type}</td>
                    <td>{item.qty}</td>
                    <td>{item.price}</td>
                    <td>{item.value}</td>
                    <td className="positive">{item.pnl}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>

          <div className="panel chartPanel">
            <div className="panelHeader">
              <div>
                <h2>{selectedPosition ? `${selectedPosition.symbol} K 线预览` : "K 线预览"}</h2>
                <p>
                  {selectedPosition
                    ? "当前为前端 mock 图形，占位等待 Go 聚合链路接入"
                    : "点击左侧持仓中的股票或 ETF 后显示预览"}
                </p>
              </div>
              {selectedPosition ? (
                <div className="segmented" aria-label="K 线周期">
                  <button className="selected">1D</button>
                  <button>1W</button>
                  <button>1M</button>
                </div>
              ) : null}
            </div>

            {selectedPosition ? (
              <div className="chart" aria-label={`${selectedPosition.symbol} mock K 线图`}>
                {candles.map((item, index) => (
                  <span
                    key={index}
                    className={item.positive ? "candle up" : "candle down"}
                    style={{ height: `${item.height}px` }}
                  />
                ))}
              </div>
            ) : (
              <div className="emptyState">
                <MousePointerClick size={28} />
                <strong>等待选择持仓</strong>
                <span>从左侧点击一只股票后，这里会出现对应的 K 线预览。</span>
              </div>
            )}
          </div>
        </section>

        <section className="fullWidthSection">
          <div className="panel">
            <div className="panelHeader">
              <div>
                <h2>订单状态</h2>
                <p>第三层保持只读展示，当前不提供交易执行能力</p>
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

        <section className="fullWidthSection">
          <div className="panel">
            <div className="panelHeader">
              <div>
                <h2>本次会话</h2>
                <p>后续接入用户操作日志</p>
              </div>
            </div>
            <div className="logList">
              {logs.map((item) => (
                <div className="logRow" key={item}>{item}</div>
              ))}
            </div>
          </div>
        </section>

        <section className="fullWidthSection">
          <div className="panel safetyPanel">
            <div className="panelHeader">
              <div>
                <h2>阶段边界</h2>
                <p>第一阶段只展示信息，不提供真实下单路径</p>
              </div>
              <ShieldCheck size={21} />
            </div>
            <div className="disabledActions">
              <button disabled><Lock size={16} /> 交易提交已禁用</button>
              <button disabled><Lock size={16} /> 条件单创建已禁用</button>
              <button disabled><Lock size={16} /> 自动规则执行已禁用</button>
            </div>
          </div>
        </section>
      </section>
    </main>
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
