import { useState } from "react";
import { useNavigate } from "react-router-dom";
import AlertBanner from "../components/AlertBanner";
import LoadingSpinner from "../components/LoadingSpinner";
import { api } from "../services/api";

const INTERESTS = ["Culture", "Beach", "Adventure", "Nature", "Food", "Shopping", "Relaxation"];
const MONTHS = [
  "January", "February", "March", "April", "May", "June",
  "July", "August", "September", "October", "November", "December",
];

export default function TravelSearchPage() {
  const navigate = useNavigate();

  const [budget, setBudget] = useState(1500);
  const [days, setDays] = useState(5);
  const [interest, setInterest] = useState("Culture");
  const [travelMonth, setTravelMonth] = useState("October");
  const [departureCity, setDepartureCity] = useState("Hyderabad");
  const [result, setResult] = useState(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");

  const handleSearch = async (e) => {
    e.preventDefault();
    setError("");
    if (budget < 100) {
      setError("Budget must be at least $100.");
      return;
    }
    setLoading(true);
    try {
      const data = await api.searchTravel({
        budget: Number(budget),
        days: Number(days),
        interest,
        travel_month: travelMonth,
        departure_city: departureCity,
      });
      setResult(data);
    } catch (err) {
      setError(err.message || "Unable to search destinations.");
    } finally {
      setLoading(false);
    }
  };

  const openDestinationHotels = (dest) => {
    navigate(`/hotels?destination=${encodeURIComponent(dest)}`);
  };

  const openDestinationTransport = (dest) => {
    const dep = departureCity.trim() || "London";
    navigate(
      `/transport?departure=${encodeURIComponent(dep)}&destination=${encodeURIComponent(dest)}`
    );
  };

  const planTripFor = (dest) => {
    navigate(
      `/trips?destination=${encodeURIComponent(dest)}&departure=${encodeURIComponent(
        departureCity.trim() || "Hyderabad"
      )}&budget=${encodeURIComponent(budget)}`
    );
  };

  return (
    <div>
      <div className="page-header">
        <div>
          <h1 className="page-title">Travel Search & Destination Finder</h1>
          <p className="page-subtitle">
            Find destinations matched to your budget, duration, and travel interests.
          </p>
        </div>
      </div>

      <AlertBanner type="error" message={error} onDismiss={() => setError("")} />

      <form onSubmit={handleSearch} className="card" style={{ marginBottom: "1.5rem" }}>
        <div className="grid grid-3">
          <div className="form-group">
            <label className="form-label" htmlFor="search-departure">
              Departure City
            </label>
            <input
              id="search-departure"
              type="text"
              className="form-control"
              value={departureCity}
              onChange={(e) => setDepartureCity(e.target.value)}
              placeholder="e.g. Hyderabad, London"
            />
          </div>

          <div className="form-group">
            <label className="form-label" htmlFor="search-budget">
              Estimated Budget (USD)
            </label>
            <input
              id="search-budget"
              type="number"
              min="100"
              max="100000"
              className="form-control"
              value={budget}
              onChange={(e) => setBudget(e.target.value)}
            />
          </div>

          <div className="form-group">
            <label className="form-label" htmlFor="search-days">
              Duration (Days)
            </label>
            <input
              id="search-days"
              type="number"
              min="1"
              max="30"
              className="form-control"
              value={days}
              onChange={(e) => setDays(e.target.value)}
            />
          </div>

          <div className="form-group">
            <label className="form-label" htmlFor="search-interest">
              Primary Interest
            </label>
            <select
              id="search-interest"
              className="form-control"
              value={interest}
              onChange={(e) => setInterest(e.target.value)}
            >
              {INTERESTS.map((item) => (
                <option key={item} value={item}>
                  {item}
                </option>
              ))}
            </select>
          </div>

          <div className="form-group">
            <label className="form-label" htmlFor="search-month">
              Travel Month
            </label>
            <select
              id="search-month"
              className="form-control"
              value={travelMonth}
              onChange={(e) => setTravelMonth(e.target.value)}
            >
              {MONTHS.map((m) => (
                <option key={m} value={m}>
                  {m}
                </option>
              ))}
            </select>
          </div>

          <div className="form-group" style={{ justifyContent: "flex-end" }}>
            <button type="submit" className="btn btn-primary" disabled={loading}>
              {loading ? "Searching..." : "Find Destinations"}
            </button>
          </div>
        </div>
      </form>

      {loading && <LoadingSpinner message="Matching destinations to your preferences..." />}

      {result && !loading && (
        <div>
          <AlertBanner type="info" message={result.disclaimer} />

          <div className="card" style={{ marginBottom: "1.5rem" }}>
            <div className="grid grid-2" style={{ alignItems: "center" }}>
              <img
                src={result.primary_recommendation.image_url}
                alt={result.primary_recommendation.destination}
                className="card-img"
                style={{ height: "240px", marginBottom: 0 }}
              />
              <div>
                <span className="badge badge-ai">Top Match • Estimated</span>
                <h2 style={{ marginTop: "0.6rem", marginBottom: "0.35rem" }}>
                  {result.primary_recommendation.destination}, {result.primary_recommendation.country}
                </h2>
                <p style={{ color: "var(--text-muted)", marginTop: 0 }}>
                  Trip Score: <strong>{result.primary_recommendation.trip_score}/100</strong> •
                  Estimated Cost: <strong>${result.primary_recommendation.estimated_cost_usd}</strong>
                </p>

                <div className="grid grid-2" style={{ gap: "0.6rem", marginBottom: "1rem" }}>
                  <div className="metric-card">
                    <div className="metric-label">Budget Fit</div>
                    <div className="metric-value" style={{ fontSize: "1.15rem" }}>
                      {result.primary_recommendation.budget_fit}/10
                    </div>
                  </div>
                  <div className="metric-card">
                    <div className="metric-label">Activity Fit</div>
                    <div className="metric-value" style={{ fontSize: "1.15rem" }}>
                      {result.primary_recommendation.activity_fit}/10
                    </div>
                  </div>
                </div>

                <ul style={{ paddingLeft: "1.2rem", marginTop: 0, color: "var(--text-muted)" }}>
                  {result.primary_recommendation.highlights.map((h) => (
                    <li key={h}>{h}</li>
                  ))}
                </ul>

                <div style={{ display: "flex", flexWrap: "wrap", gap: "0.55rem", marginTop: "1rem" }}>
                  <button
                    type="button"
                    className="btn btn-primary btn-sm"
                    onClick={() => planTripFor(result.primary_recommendation.destination)}
                  >
                    Create Trip Here
                  </button>
                  <button
                    type="button"
                    className="btn btn-secondary btn-sm"
                    onClick={() => openDestinationHotels(result.primary_recommendation.destination)}
                  >
                    View Hotels
                  </button>
                  <button
                    type="button"
                    className="btn btn-secondary btn-sm"
                    onClick={() => openDestinationTransport(result.primary_recommendation.destination)}
                  >
                    View Transport
                  </button>
                </div>
              </div>
            </div>
          </div>

          <h2 style={{ fontSize: "1.2rem", marginBottom: "0.9rem" }}>Alternative Destinations</h2>
          <div className="grid grid-3">
            {result.alternatives.map((alt) => (
              <div key={alt.destination} className="card">
                <img src={alt.image_url} alt={alt.destination} className="card-img" />
                <h3 style={{ margin: "0 0 0.25rem" }}>
                  {alt.destination}, {alt.country}
                </h3>
                <p style={{ margin: "0 0 0.85rem", color: "var(--text-muted)", fontSize: "0.9rem" }}>
                  Score {alt.trip_score}/100 • Est. ${alt.estimated_cost_usd}
                </p>
                <div style={{ display: "flex", gap: "0.5rem", flexWrap: "wrap" }}>
                  <button
                    type="button"
                    className="btn btn-secondary btn-sm"
                    onClick={() => planTripFor(alt.destination)}
                  >
                    Plan Trip
                  </button>
                  <button
                    type="button"
                    className="btn btn-secondary btn-sm"
                    onClick={() => openDestinationHotels(alt.destination)}
                  >
                    Hotels
                  </button>
                </div>
              </div>
            ))}
          </div>
        </div>
      )}
    </div>
  );
}
