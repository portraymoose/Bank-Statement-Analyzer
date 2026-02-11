import React from "react";
import {
  BarChart,
  Bar,
  XAxis,
  YAxis,
  CartesianGrid,
  Tooltip,
  ResponsiveContainer,
  PieChart,
  Pie,
  Cell,
  Legend,
  AreaChart,
  Area,
} from "recharts";
import {
  TrendingUp,
  TrendingDown,
  Wallet,
  DollarSign,
  Activity,
  Calendar,
  ArrowUpRight,
  ArrowDownRight,
} from "lucide-react";
import "./Dashboard.css";

// Utility to format currency - символ ВСЕГДА после суммы для всех валют
const formatMoney = (amount, currency = "USD") => {
  return `${new Intl.NumberFormat("en-US", {
    minimumFractionDigits: 2,
    maximumFractionDigits: 2,
  }).format(amount)} ${currency}`;
};

// Colors for charts
const COLORS = [
  "#3b82f6",
  "#10b981",
  "#f59e0b",
  "#ef4444",
  "#8b5cf6",
  "#ec4899",
  "#6366f1",
  "#14b8a6",
];

export const Dashboard = ({ data, onReset }) => {
  const { basic_metrics, categories, temporal_insights, stability_analysis } =
    data;

  // Получаем валюту из basic_metrics
  const currency = basic_metrics?.currency || "USD";

  // Transform data for charts
  const categoryChartData = categories
    .map((c) => ({
      name: c.category,
      value: c.total,
    }))
    .sort((a, b) => b.value - a.value);

  const hourlyChartData = temporal_insights.peak_hours
    .map((h) => ({
      hour: `${h.hour}:00`,
      amount: h.total,
      count: h.count,
    }))
    .sort((a, b) => parseInt(a.hour) - parseInt(b.hour));

  const daysMap = ["Sun", "Mon", "Tue", "Wed", "Thu", "Fri", "Sat"];

  // Обертка для форматирования с нужной валютой
  const formatWithCurrency = (amount) => formatMoney(amount, currency);

  return (
    <div className="dashboard-container">
      {/* Header */}
      <div className="dashboard-header">
        <div>
          <h1 className="dashboard-title">Financial Overview</h1>
          <p className="dashboard-subtitle">
            Analysis generated from {basic_metrics.total_transactions}{" "}
            transactions
          </p>
        </div>
        <button onClick={onReset} className="reset-button">
          Upload New Statement
        </button>
      </div>

      {/* KPI Cards */}
      <div className="kpi-grid">
        <KPICard
          title="Total Income"
          amount={basic_metrics.total_income}
          currency={currency}
          icon={<TrendingUp className="text-emerald-500 w-5 h-5" />}
          trend="Inflow"
          trendClass="trend-positive"
        />
        <KPICard
          title="Total Expenses"
          amount={basic_metrics.total_expenses}
          currency={currency}
          icon={<TrendingDown className="text-red-500 w-5 h-5" />}
          trend="Outflow"
          trendClass="trend-negative"
        />
        <KPICard
          title="Net Cash Flow"
          amount={basic_metrics.net_cash_flow}
          currency={currency}
          icon={<Wallet className="text-blue-500 w-5 h-5" />}
          trend={basic_metrics.net_cash_flow >= 0 ? "Positive" : "Negative"}
          trendClass={
            basic_metrics.net_cash_flow >= 0
              ? "trend-positive"
              : "trend-negative"
          }
        />
        <KPICard
          title="Final Balance"
          amount={basic_metrics.final_balance}
          currency={currency}
          icon={<DollarSign className="text-indigo-500 w-5 h-5" />}
          trend={`Initial: ${formatWithCurrency(
            basic_metrics.initial_balance
          )}`}
          trendClass="trend-neutral"
        />
      </div>

      {/* Main Charts Row */}
      <div className="charts-row">
        {/* Expenses by Category */}
        <div className="chart-card col-span-2">
          <h3 className="chart-title">Spending by Category</h3>
          <div style={{ height: "20rem", width: "100%" }}>
            <ResponsiveContainer width="100%" height="100%">
              <BarChart
                data={categoryChartData}
                layout="vertical"
                margin={{ top: 5, right: 30, left: 40, bottom: 5 }}
              >
                <CartesianGrid
                  strokeDasharray="3 3"
                  horizontal={false}
                  stroke="#e2e8f0"
                />
                <XAxis type="number" hide />
                <YAxis
                  dataKey="name"
                  type="category"
                  width={100}
                  tick={{ fill: "#64748b", fontSize: 12 }}
                  interval={0}
                />
                <Tooltip
                  cursor={{ fill: "#f1f5f9" }}
                  contentStyle={{
                    borderRadius: "8px",
                    border: "none",
                    boxShadow: "0 4px 6px -1px rgb(0 0 0 / 0.1)",
                  }}
                  formatter={(value) => formatWithCurrency(value)}
                />
                <Bar
                  dataKey="value"
                  fill="#3b82f6"
                  radius={[0, 4, 4, 0]}
                  barSize={20}
                >
                  {categoryChartData.map((entry, index) => (
                    <Cell
                      key={`cell-${index}`}
                      fill={COLORS[index % COLORS.length]}
                    />
                  ))}
                </Bar>
              </BarChart>
            </ResponsiveContainer>
          </div>
        </div>

        {/* Category Donut */}
        <div className="chart-card">
          <h3 className="chart-title">Composition</h3>
          <div style={{ height: "16rem", width: "100%" }}>
            <ResponsiveContainer width="100%" height="100%">
              <PieChart>
                <Pie
                  data={categoryChartData}
                  cx="50%"
                  cy="50%"
                  innerRadius={60}
                  outerRadius={80}
                  paddingAngle={5}
                  dataKey="value"
                >
                  {categoryChartData.map((entry, index) => (
                    <Cell
                      key={`cell-${index}`}
                      fill={COLORS[index % COLORS.length]}
                    />
                  ))}
                </Pie>
                <Tooltip formatter={(value) => formatWithCurrency(value)} />
                <Legend
                  layout="horizontal"
                  verticalAlign="bottom"
                  align="center"
                  iconSize={8}
                  wrapperStyle={{ fontSize: "10px", paddingTop: "20px" }}
                />
              </PieChart>
            </ResponsiveContainer>
          </div>
          <div style={{ textAlign: "center", marginTop: "1rem" }}>
            <p className="dashboard-subtitle">
              Top expense:{" "}
              <span style={{ fontWeight: 500, color: "#334155" }}>
                {categoryChartData[0]?.name}
              </span>
            </p>
          </div>
        </div>
      </div>

      {/* Stability & Temporal Analysis */}
      <div className="charts-row">
        {/* Peak Spending Hours */}
        <div className="chart-card">
          <div className="chart-header">
            <h3 className="chart-title" style={{ marginBottom: 0 }}>
              Peak Spending Hours
            </h3>
            <Activity className="w-4 h-4 text-slate-400" />
          </div>
          <div style={{ height: "12rem", width: "100%" }}>
            <ResponsiveContainer width="100%" height="100%">
              <BarChart
                data={hourlyChartData}
                margin={{ top: 10, right: 10, left: 0, bottom: 20 }}
              >
                <CartesianGrid
                  strokeDasharray="3 3"
                  stroke="#e2e8f0"
                  vertical={false}
                />
                <XAxis
                  dataKey="hour"
                  tick={{ fill: "#64748b", fontSize: 12 }}
                  axisLine={false}
                  tickLine={false}
                />
                <YAxis
                  tick={{ fill: "#64748b", fontSize: 12 }}
                  axisLine={false}
                  tickLine={false}
                  tickFormatter={(value) => formatWithCurrency(value)}
                />
                <Tooltip
                  formatter={(value) => formatWithCurrency(value)}
                  contentStyle={{
                    borderRadius: "8px",
                    border: "none",
                    boxShadow: "0 4px 6px -1px rgb(0 0 0 / 0.1)",
                  }}
                  labelFormatter={(label) => `Hour: ${label}`}
                />
                <Bar
                  dataKey="amount"
                  fill="#8b5cf6"
                  radius={[4, 4, 0, 0]}
                  barSize={30}
                />
              </BarChart>
            </ResponsiveContainer>
          </div>
          <div
            style={{
              marginTop: "0.5rem",
              fontSize: "0.875rem",
              color: "#475569",
            }}
          >
            <p>
              Most transactions occur at{" "}
              <span style={{ fontWeight: 700, color: "#1e293b" }}>
                {
                  hourlyChartData.reduce(
                    (max, current) =>
                      current.count > max.count ? current : max,
                    hourlyChartData[0]
                  )?.hour
                }
              </span>{" "}
              (
              {
                hourlyChartData.reduce(
                  (max, current) => (current.count > max.count ? current : max),
                  hourlyChartData[0]
                )?.count
              }{" "}
              transactions)
            </p>
          </div>
        </div>

        {/* Weekly Patterns */}
        <div className="chart-card">
          <div className="chart-header">
            <h3 className="chart-title" style={{ marginBottom: 0 }}>
              Weekly Patterns
            </h3>
            <Calendar className="w-4 h-4 text-slate-400" />
          </div>
          <div style={{ padding: "0.5rem 0" }}>
            <div
              style={{
                display: "flex",
                alignItems: "center",
                marginBottom: "1rem",
              }}
            >
              <div
                style={{
                  width: "3rem",
                  height: "3rem",
                  borderRadius: "0.5rem",
                  backgroundColor: "#10b98120",
                  display: "flex",
                  alignItems: "center",
                  justifyContent: "center",
                  marginRight: "1rem",
                }}
              >
                <DollarSign className="w-5 h-5 text-emerald-500" />
              </div>
              <div>
                <div style={{ fontSize: "0.75rem", color: "#64748b" }}>
                  Most Expensive Day
                </div>
                <div
                  style={{
                    fontSize: "1rem",
                    fontWeight: 600,
                    color: "#334155",
                  }}
                >
                  {
                    daysMap[
                      temporal_insights.weekday_insights.most_expensive_day
                        .weekday
                    ]
                  }
                </div>
                <div style={{ fontSize: "0.75rem", color: "#64748b" }}>
                  {formatWithCurrency(
                    temporal_insights.weekday_insights.most_expensive_day.total
                  )}
                </div>
              </div>
            </div>

            <div style={{ display: "flex", alignItems: "center" }}>
              <div
                style={{
                  width: "3rem",
                  height: "3rem",
                  borderRadius: "0.5rem",
                  backgroundColor: "#3b82f620",
                  display: "flex",
                  alignItems: "center",
                  justifyContent: "center",
                  marginRight: "1rem",
                }}
              >
                <Activity className="w-5 h-5 text-blue-500" />
              </div>
              <div>
                <div style={{ fontSize: "0.75rem", color: "#64748b" }}>
                  Most Active Day
                </div>
                <div
                  style={{
                    fontSize: "1rem",
                    fontWeight: 600,
                    color: "#334155",
                  }}
                >
                  {
                    daysMap[
                      temporal_insights.weekday_insights
                        .day_with_most_transactions.weekday
                    ]
                  }
                </div>
                <div style={{ fontSize: "0.75rem", color: "#64748b" }}>
                  {
                    temporal_insights.weekday_insights
                      .day_with_most_transactions.count
                  }{" "}
                  transactions
                </div>
              </div>
            </div>
          </div>

          <div
            style={{
              marginTop: "1rem",
              padding: "0.75rem",
              backgroundColor: "#f8fafc",
              borderRadius: "0.5rem",
              fontSize: "0.75rem",
              color: "#475569",
            }}
          >
            <div style={{ fontWeight: 600, marginBottom: "0.25rem" }}>
              Top Spending Days:
            </div>
            <ul style={{ margin: 0, paddingLeft: "1rem" }}>
              {temporal_insights.peak_days.slice(0, 3).map((day, index) => (
                <li key={index} style={{ marginBottom: "0.25rem" }}>
                  Day {day.day}: {formatWithCurrency(day.total)} ({day.count}{" "}
                  transactions)
                </li>
              ))}
            </ul>
          </div>
        </div>

        {/* Expense Stats */}
        <div className="chart-card">
          <div className="chart-header">
            <h3 className="chart-title" style={{ marginBottom: 0 }}>
              Expense Analytics
            </h3>
            <div
              style={{
                backgroundColor: "#f1f5f9",
                padding: "0.375rem",
                borderRadius: "0.375rem",
              }}
            >
              <span
                style={{
                  fontSize: "0.75rem",
                  fontWeight: 700,
                  color: "#475569",
                }}
              >
                AVG: {formatWithCurrency(basic_metrics.average_expense)}
              </span>
            </div>
          </div>
          <ul style={{ listStyle: "none", padding: 0, margin: 0 }}>
            <li className="list-item">
              <span className="list-label">Median Expense</span>
              <span className="list-value">
                {formatWithCurrency(
                  stability_analysis.expense_stability.median_expense
                )}
              </span>
            </li>
            <li className="list-item">
              <span className="list-label">Min Transaction</span>
              <span className="list-value">
                {formatWithCurrency(
                  stability_analysis.expense_stability.min_expense
                )}
              </span>
            </li>
            <li className="list-item">
              <span className="list-label">Max Transaction</span>
              <span className="list-value">
                {formatWithCurrency(
                  stability_analysis.expense_stability.max_expense
                )}
              </span>
            </li>
            <div className="divider"></div>
            <li className="list-item">
              <span className="list-label">Biggest Drop</span>
              <span className="list-value" style={{ color: "#e11d48" }}>
                -
                {formatWithCurrency(
                  stability_analysis.balance_stability.max_daily_drop
                )}
              </span>
            </li>
          </ul>
        </div>
      </div>
    </div>
  );
};

const KPICard = ({ title, amount, currency, icon, trend, trendClass }) => (
  <div className="kpi-card">
    <div className="kpi-header">
      <span className="kpi-title">{title}</span>
      <div className="kpi-icon-wrapper">{icon}</div>
    </div>
    <div>
      <h2 className="kpi-amount">{formatMoney(amount, currency)}</h2>
      <div className="kpi-trend">
        {trend === "Positive" || trend === "Inflow" ? (
          <ArrowUpRight className={`w-3 h-3 ${trendClass}`} />
        ) : (
          <ArrowDownRight className={`w-3 h-3 ${trendClass}`} />
        )}
        <span className={`trend-text ${trendClass}`}>{trend}</span>
      </div>
    </div>
  </div>
);
