import React, { useState } from "react";
import { createRoot } from "react-dom/client";
import { Activity, BarChart3, BriefcaseBusiness, Clock, Lock, Settings } from "lucide-react";
import "./styles.css";

const account = {
  net: "$100,000.00",
  cash: "$25,000.00",
  buyingPower: "$50,000.00",
  pnl: "+$123.45"
};

const positions = [
  { symbol: "AAPL", type: "STK", qty: 10, price: "$191.12", pnl: "+$59.20" },
  { symbol: "SPY", type: "ETF", qty: 5, price: "$522.40", pnl: "+$62.00" }
];

const candles = Array.from({ length: 28 }, (_, index) => {
  const height = 32 + ((index * 17) % 84);
  const positive = index % 3 !== 0;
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
      // 后端未启动时仍允许进入 mock 面板，方便先体验 PC 页面。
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
            <p className="eyebrow">PC Web 优先 · iOS 风格</p>
            <h1>账户信息展示</h1>
          </div>
          <div className="status">IBKR Paper 已连接</div>
        </header>

        <section className="metricGrid">
          <Metric label="净清算价值" value={account.net} />
          <Metric label="现金余额" value={account.cash} />
          <Metric label="购买力" value={account.buyingPower} />
          <Metric label="当日盈亏" value={account.pnl} positive />
        </section>

        <section className="mainGrid">
          <div className="panel chartPanel">
            <div className="panelHeader">
              <div>
                <h2>AAPL K 线</h2>
                <p>Go 负责聚合、周期转换与缓存</p>
              </div>
              <div className="segmented">
                <button className="selected">1D</button>
                <button>1W</button>
                <button>1M</button>
              </div>
            </div>
            <div className="chart">
              {candles.map((item, index) => (
                <span
                  key={index}
                  className={item.positive ? "candle up" : "candle down"}
                  style={{ height: `${item.height}px` }}
                />
              ))}
            </div>
          </div>

          <div className="panel">
            <div className="panelHeader">
              <div>
                <h2>阶段边界</h2>
                <p>第一阶段无真实下单路径</p>
              </div>
              <Lock size={20} />
            </div>
            <div className="disabledActions">
              <button disabled>交易提交已禁用</button>
              <button disabled>条件单创建已禁用</button>
              <button disabled>自动规则执行已禁用</button>
            </div>
          </div>
        </section>

        <section className="panel">
          <div className="panelHeader">
            <div>
              <h2>当前持仓</h2>
              <p>股票与 ETF 信息展示</p>
            </div>
          </div>
          <table>
            <thead>
              <tr>
                <th>代码</th>
                <th>类型</th>
                <th>数量</th>
                <th>价格</th>
                <th>未实现盈亏</th>
              </tr>
            </thead>
            <tbody>
              {positions.map((item) => (
                <tr key={item.symbol}>
                  <td>{item.symbol}</td>
                  <td>{item.type}</td>
                  <td>{item.qty}</td>
                  <td>{item.price}</td>
                  <td className="positive">{item.pnl}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </section>
      </section>
    </main>
  );
}

function Metric(props: { label: string; value: string; positive?: boolean }) {
  return (
    <div className="metric">
      <span>{props.label}</span>
      <strong className={props.positive ? "positive" : ""}>{props.value}</strong>
    </div>
  );
}

createRoot(document.getElementById("root")!).render(
  <React.StrictMode>
    <App />
  </React.StrictMode>
);
