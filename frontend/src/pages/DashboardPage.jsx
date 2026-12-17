import { useEffect, useState } from "react";
import { Link } from "react-router-dom";
import AlertBanner from "../components/AlertBanner";
import EmptyState from "../components/EmptyState";
import LoadingSpinner from "../components/LoadingSpinner";
import { api } from "../services/api";
import { useAuth } from "../services/authContext";

export default function DashboardPage() {
  const { user } = useAuth();
  const [summary, setSummary] = useState(null);
  const [trips, setTrips] = useState([]);
  const [bookings, setBookings] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");

  useEffect(() => {
    let active = true;
    Promise.all([api.getDashboardSummary(), api.listTrips(), api.listBookings()])
      .then(([summaryData, tripList, bookingList]) => {
        if (!active) return;
        setSummary(summaryData);
        setTrips(tripList);
        setBookings(bookingList);
      })
      .catch((err) => {
        if (active) setError(err.message || "Unable to load dashboard data.");
      })
      .finally(() => {
        if (active) setLoading(false);
      });
    return () => {
      active = false;
    };
  }, []);

  if (loading) {
    return <LoadingSpinner message="Loading your dashboard from MySQL..." />;
  }

  const maxSpend = Math.max(
    1,
    ...(summary?.spending_by_destination?.map((item) => item.amount) || [1])
  );

  return (
    <div>
      <div className="page-header">
        <div>
          <h1 className="page-title">Welcome, {user?.name}</h1>
          <p className="page-subtitle">
            Live overview of your saved trips, simulated bookings, and estimated spending.
          </p>
        </div>
        <div style={{ display: "flex", gap: "0.6rem", flexWrap: "wrap" }}>
          <Link to="/trips" className="btn btn-primary btn-sm">
            New Trip
          </Link>
          <Link to="/itinerary" className="btn btn-secondary btn-sm">
            AI Itinerary
          </Link>
        </div>
      </div>

      <AlertBanner type="error" message={error} onDismiss={() => setError("")} />

      {summary && (
        <div className="grid grid-4" style={{ marginBottom: "1.5rem" }}>
          <div className="metric-card">
            <div className="metric-label">Saved Trips</div>
            <div className="metric-value">{summary.total_trips}</div>
          </div>
          <div className="metric-card">
            <div className="metric-label">Upcoming Trips</div>
            <div className="metric-value">{summary.upcoming_trips}</div>
          </div>
          <div className="metric-card">
            <div className="metric-label">Active Bookings</div>
            <div className="metric-value">{summary.active_bookings}</div>
          </div>
          <div className="metric-card">
            <div className="metric-label">Simulated Spend</div>
            <div className="metric-value">${summary.total_estimated_spent.toLocaleString()}</div>
          </div>
        </div>
      )}

      {trips.length === 0 && bookings.length === 0 ? (
        <EmptyState
          title="No trips or bookings yet"
          description="Create your first trip to generate an AI itinerary, explore hotels and transport, and track your budget."
          actionLabel="Create Your First Trip"
          actionTo="/trips"
        />
      ) : (
        <div className="grid grid-2">
          <section className="card">
            <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center", marginBottom: "1rem" }}>
              <h2 style={{ margin: 0, fontSize: "1.15rem" }}>Recent Saved Trips</h2>
              <Link to="/trips" className="btn btn-secondary btn-sm">
                View All
              </Link>
            </div>
            {trips.length === 0 ? (
              <p style={{ color: "var(--text-muted)" }}>No saved trips yet.</p>
            ) : (
              <div style={{ display: "flex", flexDirection: "column", gap: "0.75rem" }}>
                {trips.slice(0, 4).map((trip) => (
                  <div key={trip.id} className="metric-card" style={{ display: "flex", justifyContent: "space-between", alignItems: "center", gap: "0.75rem" }}>
                    <div>
                      <strong>
                        {trip.departure_city} to {trip.destination}
                      </strong>
                      <div style={{ fontSize: "0.85rem", color: "var(--text-muted)" }}>
                        {trip.start_date} to {trip.end_date} • {trip.travellers} traveller(s)
                      </div>
                    </div>
                    <Link to={`/trips/${trip.id}`} className="btn btn-secondary btn-sm">
                      Open
                    </Link>
                  </div>
                ))}
              </div>
            )}
          </section>

          <section className="card">
            <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center", marginBottom: "1rem" }}>
              <h2 style={{ margin: 0, fontSize: "1.15rem" }}>Estimated Spending by Destination</h2>
              <Link to="/bookings" className="btn btn-secondary btn-sm">
                Bookings ({summary?.total_bookings || 0})
              </Link>
            </div>

            {summary?.spending_by_destination?.length > 0 ? (
              <div>
                {summary.spending_by_destination.map((row) => (
                  <div key={row.destination} className="bar-row">
                    <div style={{ display: "flex", justifyContent: "space-between", fontSize: "0.9rem" }}>
                      <span>
                        {row.destination} ({row.booking_count} booking{row.booking_count > 1 ? "s" : ""})
                      </span>
                      <strong>${row.amount.toLocaleString()}</strong>
                    </div>
                    <div className="bar-track">
                      <div
                        className="bar-fill"
                        style={{ width: `${Math.max(8, (row.amount / maxSpend) * 100)}%` }}
                      />
                    </div>
                  </div>
                ))}
              </div>
            ) : (
              <p style={{ color: "var(--text-muted)" }}>
                No active simulated bookings yet. Book a hotel or transport option to see spending analytics.
              </p>
            )}
          </section>
        </div>
      )}
    </div>
  );
}
