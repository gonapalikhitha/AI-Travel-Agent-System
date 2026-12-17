import { useEffect, useState } from "react";
import { Link, useNavigate, useSearchParams } from "react-router-dom";
import AlertBanner from "../components/AlertBanner";
import LoadingSpinner from "../components/LoadingSpinner";
import { api } from "../services/api";
import { useAuth } from "../services/authContext";

export default function TransportPage() {
  const [searchParams] = useSearchParams();
  const navigate = useNavigate();
  const { isAuthenticated } = useAuth();

  const [departureCity, setDepartureCity] = useState(
    searchParams.get("departure") || "Hyderabad"
  );
  const [destination, setDestination] = useState(searchParams.get("destination") || "Paris");
  const [travellers, setTravellers] = useState(1);
  const [modeFilter, setModeFilter] = useState("All");
  const [data, setData] = useState(null);
  const [trips, setTrips] = useState([]);
  const [selectedTripId, setSelectedTripId] = useState(searchParams.get("tripId") || "");
  const [loading, setLoading] = useState(false);
  const [bookingBusy, setBookingBusy] = useState("");
  const [error, setError] = useState("");
  const [success, setSuccess] = useState("");

  const fetchTransport = async (dep, dest, count) => {
    if (!dep.trim() || !dest.trim()) return;
    setError("");
    setLoading(true);
    try {
      const res = await api.getTransport(dep.trim(), dest.trim(), Number(count));
      setData(res);
    } catch (err) {
      setError(err.message || "Unable to load transportation options.");
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchTransport(departureCity, destination, travellers);
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, []);

  useEffect(() => {
    if (!isAuthenticated) return;
    api
      .listTrips()
      .then((list) => {
        setTrips(list);
        if (!selectedTripId && list.length > 0) {
          setSelectedTripId(String(list[0].id));
        }
      })
      .catch(() => {});
  }, [isAuthenticated, selectedTripId]);

  const handleSearch = (e) => {
    e.preventDefault();
    if (departureCity.trim().length < 2 || destination.trim().length < 2) {
      setError("Enter both departure city and destination.");
      return;
    }
    fetchTransport(departureCity, destination, travellers);
  };

  const handleBookTransport = async (option) => {
    setError("");
    setSuccess("");
    if (!isAuthenticated) {
      navigate("/login", { state: { from: "/transport" } });
      return;
    }
    if (!selectedTripId) {
      setError("Please select or create a saved trip first.");
      return;
    }
    setBookingBusy(option.id);
    try {
      const booking = await api.createBooking({
        trip_id: Number(selectedTripId),
        booking_type: "transport",
        item_id: option.id,
      });
      setSuccess(
        `Simulated transport booking confirmed: ${booking.item_name} ($${booking.estimated_amount}).`
      );
    } catch (err) {
      setError(err.message || "Unable to create transport booking.");
    } finally {
      setBookingBusy("");
    }
  };

  const filteredOptions =
    data?.options?.filter((opt) => modeFilter === "All" || opt.type === modeFilter) || [];

  return (
    <div>
      <div className="page-header">
        <div>
          <h1 className="page-title">Transportation Results</h1>
          <p className="page-subtitle">
            Compare simulated flights, trains, buses, and local transit options.
          </p>
        </div>
        {isAuthenticated && (
          <Link to="/bookings" className="btn btn-secondary btn-sm">
            View Booking History
          </Link>
        )}
      </div>

      <AlertBanner type="error" message={error} onDismiss={() => setError("")} />
      <AlertBanner type="success" message={success} onDismiss={() => setSuccess("")} />
      {data?.disclaimer && <AlertBanner type="info" message={data.disclaimer} />}

      <form onSubmit={handleSearch} className="card" style={{ marginBottom: "1.5rem" }}>
        <div className="grid grid-4">
          <div className="form-group">
            <label className="form-label" htmlFor="tr-departure">
              Departure City
            </label>
            <input
              id="tr-departure"
              type="text"
              className="form-control"
              value={departureCity}
              onChange={(e) => setDepartureCity(e.target.value)}
              required
            />
          </div>

          <div className="form-group">
            <label className="form-label" htmlFor="tr-destination">
              Destination
            </label>
            <input
              id="tr-destination"
              type="text"
              className="form-control"
              value={destination}
              onChange={(e) => setDestination(e.target.value)}
              required
            />
          </div>

          <div className="form-group">
            <label className="form-label" htmlFor="tr-travellers">
              Travellers
            </label>
            <input
              id="tr-travellers"
              type="number"
              min="1"
              max="20"
              className="form-control"
              value={travellers}
              onChange={(e) => setTravellers(e.target.value)}
            />
          </div>

          {isAuthenticated ? (
            <div className="form-group">
              <label className="form-label" htmlFor="tr-trip">
                Attach to Trip
              </label>
              <select
                id="tr-trip"
                className="form-control"
                value={selectedTripId}
                onChange={(e) => setSelectedTripId(e.target.value)}
              >
                <option value="">-- Select Trip --</option>
                {trips.map((t) => (
                  <option key={t.id} value={t.id}>
                    #{t.id}: {t.departure_city} to {t.destination}
                  </option>
                ))}
              </select>
            </div>
          ) : (
            <div className="form-group" style={{ justifyContent: "flex-end" }}>
              <Link to="/login" className="btn btn-secondary">
                Sign in to Book
              </Link>
            </div>
          )}
        </div>

        <div style={{ display: "flex", flexWrap: "wrap", justifyContent: "space-between", alignItems: "center", gap: "0.75rem", marginTop: "1rem" }}>
          <button type="submit" className="btn btn-primary" disabled={loading}>
            {loading ? "Searching..." : "Search Routes"}
          </button>

          <div className="chip-group">
            {["All", "Flight", "Train", "Bus"].map((mode) => (
              <button
                key={mode}
                type="button"
                className={`chip ${modeFilter === mode ? "selected" : ""}`}
                onClick={() => setModeFilter(mode)}
              >
                {mode}
              </button>
            ))}
          </div>
        </div>
      </form>

      {loading && <LoadingSpinner message="Fetching simulated route options..." />}

      {!loading && data && (
        <div className="grid" style={{ gap: "1.5rem" }}>
          <div className="grid grid-3">
            {filteredOptions.map((option) => (
              <article key={option.id} className="card" style={{ display: "flex", flexDirection: "column", justifyContent: "space-between" }}>
                <div>
                  <span className="badge badge-demo">Simulated {option.type}</span>
                  <h3 style={{ margin: "0.55rem 0 0.25rem" }}>{option.provider}</h3>
                  <p style={{ margin: "0 0 0.5rem", color: "var(--text-muted)", fontSize: "0.9rem" }}>
                    {option.departure_city} to {option.destination}
                  </p>
                  <p style={{ margin: "0 0 0.75rem", fontSize: "0.88rem", color: "var(--text-muted)" }}>
                    {option.departure_time} - {option.arrival_time} ({option.duration})
                  </p>
                </div>
                <div>
                  <div style={{ fontSize: "1.2rem", fontWeight: 800, marginBottom: "0.2rem" }}>
                    ${option.total_price}{" "}
                    <span style={{ fontSize: "0.85rem", fontWeight: 500, color: "var(--text-muted)" }}>
                      total est. (${option.price_per_traveler}/person)
                    </span>
                  </div>
                  <p style={{ marginTop: 0, fontSize: "0.78rem", color: "var(--text-muted)" }}>
                    Final price is computed on the backend from the selected trip's traveller count.
                  </p>
                  <button
                    type="button"
                    className="btn btn-primary"
                    style={{ width: "100%" }}
                    disabled={bookingBusy === option.id}
                    onClick={() => handleBookTransport(option)}
                  >
                    {bookingBusy === option.id ? "Booking..." : "Create Simulated Booking"}
                  </button>
                </div>
              </article>
            ))}
          </div>

          <section className="card">
            <h2 style={{ marginTop: 0, fontSize: "1.2rem" }}>
              Local Transit in {data.destination}
            </h2>
            <div className="grid grid-3">
              {data.local_transport.map((lt) => (
                <div key={lt.id} className="metric-card">
                  <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center", gap: "0.5rem" }}>
                    <strong>{lt.name}</strong>
                    {lt.recommended && <span className="badge badge-confirmed">Recommended</span>}
                  </div>
                  <p style={{ margin: "0.4rem 0", fontSize: "0.88rem", color: "var(--text-muted)" }}>
                    {lt.description}
                  </p>
                  <div style={{ fontSize: "0.85rem", fontWeight: 600 }}>{lt.price_range}</div>
                </div>
              ))}
            </div>
          </section>
        </div>
      )}
    </div>
  );
}
