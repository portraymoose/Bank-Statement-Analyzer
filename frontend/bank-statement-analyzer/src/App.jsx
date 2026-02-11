import React, { useState } from "react";
import { FileUpload } from "./components/FileUpload";
import { Dashboard } from "./components/Dashboard";
import { ForecastView } from "./components/ForecastView";
import { uploadBankStatement } from "./services/api";
import { LayoutDashboard, LineChart, PieChart } from "lucide-react";
import "./App.css";

const App = () => {
  const [data, setData] = useState(null);
  const [isLoading, setIsLoading] = useState(false);
  const [error, setError] = useState(null);
  const [activeTab, setActiveTab] = useState("dashboard");

  const handleUpload = async (file) => {
    setIsLoading(true);
    setError(null);
    try {
      const result = await uploadBankStatement(file);
      setData(result);
    } catch (err) {
      setError(
        "Failed to upload file. Please ensure the server is running and the file is a valid PDF."
      );
    } finally {
      setIsLoading(false);
    }
  };

  const handleReset = () => {
    setData(null);
    setError(null);
    setActiveTab("dashboard");
  };

  return (
    <div className="app-container">
      {/* Navbar */}
      <nav className="navbar">
        <div className="navbar-content">
          <div className="brand">
            <div className="brand-icon">
              <LayoutDashboard className="h-5 w-5 text-white" />
            </div>
            <span className="brand-name">FinAnalyzer</span>
          </div>
          {/*<div className="flex items-center">
            <span className="version-badge">v1.1.0</span>
          </div>*/}
        </div>
      </nav>

      {/* Main Content */}
      <main className="main-content">
        {!data ? (
          <div className="centered-layout">
            <FileUpload
              onUpload={handleUpload}
              isLoading={isLoading}
              error={error}
            />
          </div>
        ) : (
          <div className="content-container">
            {/* Tab Navigation */}
            <div className="tabs-container">
              <button
                className={`tab-button ${
                  activeTab === "dashboard" ? "active" : ""
                }`}
                onClick={() => setActiveTab("dashboard")}
              >
                <PieChart className="w-4 h-4" />
                <span>Overview</span>
              </button>
              <button
                className={`tab-button ${
                  activeTab === "forecast" ? "active" : ""
                }`}
                onClick={() => setActiveTab("forecast")}
              >
                <LineChart className="w-4 h-4" />
                <span>Forecast</span>
              </button>
            </div>

            {activeTab === "dashboard" ? (
              <Dashboard data={data.analysis} onReset={handleReset} />
            ) : (
              <ForecastView data={data.forecast} onReset={handleReset} />
            )}
          </div>
        )}
      </main>
    </div>
  );
};

export default App;
