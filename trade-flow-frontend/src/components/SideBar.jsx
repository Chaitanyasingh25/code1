import React, { useEffect, useState } from "react";
import axios from "axios";
import toast from "react-hot-toast";
import "./SideBar.css";
import TradeModal from "./TradeModal";
import SearchBar from "./searchbar"; // ✅ Import SearchBar

const SideBar = ({ watchlist, refresh, dashboardData, setDashboardData }) => {
  const [summary, setSummary] = useState({ investment: 0, return_pct: 0 });
  const [selectedSymbol, setSelectedSymbol] = useState(null);

  useEffect(() => {
    if (!dashboardData || dashboardData.length === 0) return;

    const totalInvestment = dashboardData.reduce((sum, s) => sum + s.investment, 0);
    const totalCurrent = dashboardData.reduce((sum, s) => sum + s.current_value, 0);
    const pnl = totalCurrent - totalInvestment;
    const return_pct = totalInvestment > 0 ? (pnl / totalInvestment) * 100 : 0;

    setSummary({
      investment: totalInvestment.toFixed(2),
      return_pct: return_pct.toFixed(2),
    });
  }, [dashboardData]);

  const handleRemove = async (symbol) => {
    const token = localStorage.getItem("token");
    try {
      await axios.delete(`http://localhost:5000/api/watchlist?symbol=${symbol}`, {
        headers: { Authorization: `Bearer ${token}` },
      });
      toast.success("Removed from watchlist!");
      refresh();
    } catch (err) {
      toast.error("Failed to remove from watchlist.");
      console.error("Error removing from watchlist", err);
    }
  };

  return (
    <aside className="sidebar glass-panel fade-in">
      {/* ✅ Search Bar inside sidebar */}
      <div className="sidebar-search">
        <SearchBar onAddToWatchlist={refresh} setDashboardData={setDashboardData} />
      </div>

      <section className="summary-card">
        <h2>💼 Investment Summary</h2>
        <div className="summary-stats">
          <p><span>Investment:</span> ₹{summary.investment}</p>
          <p>
            <span>P&L:</span>{" "}
            <span className={summary.return_pct >= 0 ? "profit" : "loss"}>
              {summary.return_pct}%
            </span>
          </p>
        </div>
      </section>

      <section className="watchlist-card">
        <h3>👀 Watchlist</h3>
        {watchlist.length === 0 ? (
          <p className="muted">No symbols added yet</p>
        ) : (
          <ul className="watchlist-list">
            {watchlist.map((item, index) => {
              const tag = item.segment?.startsWith("FUT")
                ? "Futures"
                : item.segment?.startsWith("OPT")
                ? "Options"
                : "Cash";

              return (
                <li
                  key={index}
                  className="watchlist-item slide-up"
                  onClick={() => setSelectedSymbol(item)}
                >
                  <div className="symbol-info">
                    <strong>{item.symbol}</strong> <small>({item.exchange})</small>
                    <span className="tag">{tag}</span>
                  </div>
                  <button
                    className="remove-btn"
                    onClick={(e) => {
                      e.stopPropagation();
                      handleRemove(item.symbol);
                    }}
                  >
                    ✕
                  </button>
                </li>
              );
            })}
          </ul>
        )}
      </section>

      {selectedSymbol && (
        <TradeModal
          symbol={selectedSymbol.symbol}
          exchange={selectedSymbol.exchange}
          onClose={() => setSelectedSymbol(null)}
        />
      )}
    </aside>
  );
};

export default SideBar;
