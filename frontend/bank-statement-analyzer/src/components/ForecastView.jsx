import React from "react";
import {
  ComposedChart,
  Line,
  Area,
  XAxis,
  YAxis,
  CartesianGrid,
  Tooltip,
  ResponsiveContainer,
  Legend,
  AreaChart,
} from "recharts";
import { TrendingUp, BrainCircuit, Info, Calendar } from "lucide-react";
import "./ForecastView.css";

// Format date short
const formatDate = (dateStr) => {
  const date = new Date(dateStr);
  return date.toLocaleDateString("en-US", { month: "short", day: "numeric" });
};

// Format date with year
const formatDateFull = (dateStr) => {
  const date = new Date(dateStr);
  return date.toLocaleDateString("en-US", {
    weekday: "short",
    year: "numeric",
    month: "short",
    day: "numeric",
  });
};

export const ForecastView = ({ data, onReset }) => {
  const { model_info, series_properties, history, forecast, basic_metrics } =
    data;

  const currency = basic_metrics?.currency || "BYN";

  // Format currency
  const formatMoney = (amount) => {
    if (amount == null) return "-";
    // Use number formatting only
    const number = amount.toLocaleString("en-US", {
      minimumFractionDigits: 2,
      maximumFractionDigits: 2,
    });
    // Symbol after the number
    return `${number} ${currency}`;
  };

  // 1. Full History Data for the first chart
  const historyChartData = history.map((h) => ({
    date: h.date,
    value: h.value,
  }));

  // 2. Zoomed Data: Last 3 days of history + 7 days of forecast
  // Get last 3 history points
  const lastHistoryPoints = history.slice(-3).map((h) => ({
    date: h.date,
    historyValue: h.value,
    forecastValue: null,
    ci: null,
  }));

  // Get first 7 forecast points
  const forecastSubset = forecast.slice(0, 7);
  const forecastPoints = forecastSubset.map((f) => ({
    date: f.date,
    historyValue: null,
    forecastValue: f.value,
    ci: [f.ci.lower, f.ci.upper],
  }));

  const zoomedChartData = [...lastHistoryPoints, ...forecastPoints];

  return (
    <div className="forecast-view-container">
      <div className="forecast-header">
        <div>
          <div className="forecast-title-group">
            <BrainCircuit className="w-6 h-6 text-purple-600" />
            <h1 className="forecast-title">Future Balance Forecast</h1>
          </div>
          <p className="forecast-subtitle">
            Predictions using {model_info.model_name} analysis
          </p>
        </div>
        <button onClick={onReset} className="reset-button">
          Upload New Statement
        </button>
      </div>

      {/* Top Row: Diagnostics */}
      <div className="forecast-grid-top">
        {/* Model Info */}
        <div className="info-card">
          <h3 className="card-title">
            <Info className="w-4 h-4" /> Model Diagnostics
          </h3>
          <div className="metric-group-row">
            <div className="metric-item">
              <span className="metric-label">Model</span>
              <div className="metric-value text-sm">
                {model_info.model_name}
              </div>
            </div>
            <div className="metric-item">
              <span className="metric-label">AIC Score</span>
              <div className="metric-value font-mono text-sm">
                {model_info.aic.toFixed(2)}
              </div>
            </div>
          </div>
          <div className="reason-box">
            <span className="reason-title">Why this model?</span>
            <p className="reason-text">{model_info.reason}</p>
          </div>
        </div>

        {/* Series Properties */}
        <div className="info-card">
          <h3 className="card-title">
            <TrendingUp className="w-4 h-4" /> Data Properties
          </h3>
          <div className="properties-row">
            <div className="property-mini">
              <span className="metric-label">Trend</span>
              {series_properties.has_trend ? (
                <span className="status-yes text-sm">Yes</span>
              ) : (
                <span className="status-neutral text-sm">No</span>
              )}
            </div>
            <div className="property-mini">
              <span className="metric-label">Seasonality</span>
              {series_properties.has_seasonality ? (
                <span className="status-yes text-sm">Yes</span>
              ) : (
                <span className="status-neutral text-sm">No</span>
              )}
            </div>
            <div className="property-mini">
              <span className="metric-label">Stationary</span>
              {series_properties.is_stationary ? (
                <span className="status-yes text-sm">Yes</span>
              ) : (
                <span className="status-no text-sm">No</span>
              )}
            </div>
            <div className="property-mini">
              <span className="metric-label">Length</span>
              <span className="text-slate-700 font-semibold text-sm">
                {series_properties.length}
              </span>
            </div>
          </div>
        </div>
      </div>

      {/* Forecast Table */}
      <div className="chart-section">
        <h3 className="chart-section-title">
          <Calendar className="w-5 h-5 text-slate-400" />
          7-Day Forecast Details
        </h3>
        <div className="table-container">
          <table className="forecast-table">
            <thead>
              <tr>
                <th>Date</th>
                <th>Predicted Balance</th>
                <th>Confidence Interval (95%)</th>
                <th>Status</th>
              </tr>
            </thead>
            <tbody>
              {forecastSubset.map((item, index) => (
                <tr key={index}>
                  <td className="date-cell">{formatDateFull(item.date)}</td>
                  <td className="value-cell">{formatMoney(item.value)}</td>
                  <td className="ci-cell">
                    <span className="ci-range">
                      {formatMoney(item.ci.lower)} —{" "}
                      {formatMoney(item.ci.upper)}
                    </span>
                  </td>
                  <td>
                    <span className="status-badge-table">Expected</span>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </div>

      {/* Two Charts Grid */}
      <div className="charts-split-grid">
        {/* Chart 1: Historical Trend */}
        <div className="chart-section">
          <h3 className="chart-section-title">Historical Balance Trend</h3>
          <div className="chart-wrapper-small">
            <ResponsiveContainer width="100%" height="100%">
              <AreaChart
                data={historyChartData}
                margin={{ top: 10, right: 10, left: 0, bottom: 0 }}
              >
                <defs>
                  <linearGradient id="colorHistory" x1="0" y1="0" x2="0" y2="1">
                    <stop offset="5%" stopColor="#64748b" stopOpacity={0.1} />
                    <stop offset="95%" stopColor="#64748b" stopOpacity={0} />
                  </linearGradient>
                </defs>
                <CartesianGrid
                  strokeDasharray="3 3"
                  vertical={false}
                  stroke="#f1f5f9"
                />
                <XAxis
                  dataKey="date"
                  tickFormatter={formatDate}
                  tick={{ fontSize: 10, fill: "#94a3b8" }}
                  minTickGap={40}
                />
                <YAxis
                  tickFormatter={(val) => `${formatMoney(val)}`}
                  tick={{ fontSize: 10, fill: "#94a3b8" }}
                  width={60}
                />
                <Tooltip
                  contentStyle={{
                    borderRadius: "8px",
                    border: "none",
                    boxShadow: "0 4px 6px -1px rgb(0 0 0 / 0.1)",
                    fontSize: "12px",
                  }}
                  formatter={(val) => [formatMoney(val), "Balance"]}
                />
                <Area
                  type="monotone"
                  dataKey="value"
                  stroke="#64748b"
                  fillOpacity={1}
                  fill="url(#colorHistory)"
                />
              </AreaChart>
            </ResponsiveContainer>
          </div>
        </div>

        {/* Chart 2: Zoomed Forecast */}
        <div className="chart-section">
          <h3 className="chart-section-title">10-Day Horizon (Zoomed)</h3>
          <div className="chart-wrapper-small">
            <ResponsiveContainer width="100%" height="100%">
              <ComposedChart
                data={zoomedChartData}
                margin={{ top: 10, right: 10, left: 0, bottom: 0 }}
              >
                <defs>
                  <linearGradient id="colorCi" x1="0" y1="0" x2="0" y2="1">
                    <stop offset="5%" stopColor="#818cf8" stopOpacity={0.2} />
                    <stop offset="95%" stopColor="#818cf8" stopOpacity={0} />
                  </linearGradient>
                </defs>
                <CartesianGrid
                  strokeDasharray="3 3"
                  vertical={false}
                  stroke="#f1f5f9"
                />
                <XAxis
                  dataKey="date"
                  tickFormatter={formatDate}
                  tick={{ fontSize: 10, fill: "#94a3b8" }}
                />
                <YAxis
                  tickFormatter={(val) => `${formatMoney(val)}`}
                  tick={{ fontSize: 10, fill: "#94a3b8" }}
                  width={60}
                  domain={["auto", "auto"]}
                />
                <Tooltip
                  contentStyle={{
                    borderRadius: "8px",
                    border: "none",
                    boxShadow: "0 4px 6px -1px rgb(0 0 0 / 0.1)",
                    fontSize: "12px",
                  }}
                  formatter={(value, name) => {
                    if (name === "ci")
                      return [
                        `${formatMoney(value[0])} - ${formatMoney(value[1])}`,
                        "Range",
                      ];
                    return [
                      formatMoney(value),
                      name === "historyValue" ? "History" : "Forecast",
                    ];
                  }}
                  labelStyle={{ color: "#334155", fontWeight: 600 }}
                />
                <Legend
                  verticalAlign="top"
                  height={36}
                  iconSize={8}
                  wrapperStyle={{ fontSize: "12px" }}
                />

                <Area
                  type="monotone"
                  dataKey="ci"
                  name="Confidence (95%)"
                  stroke="none"
                  fill="url(#colorCi)"
                />
                <Line
                  type="monotone"
                  dataKey="historyValue"
                  name="History (Last 3 Days)"
                  stroke="#64748b"
                  strokeWidth={2}
                  dot={{ r: 4, fill: "#64748b" }}
                />
                <Line
                  type="monotone"
                  dataKey="forecastValue"
                  name="Forecast (Next 7 Days)"
                  stroke="#4f46e5"
                  strokeWidth={2}
                  strokeDasharray="5 5"
                  dot={{
                    r: 4,
                    fill: "#4f46e5",
                    strokeWidth: 2,
                    stroke: "#fff",
                  }}
                />
              </ComposedChart>
            </ResponsiveContainer>
          </div>
        </div>
      </div>
    </div>
  );
};
