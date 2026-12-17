import { useEffect, useState } from "react";
import { Link, useSearchParams } from "react-router-dom";
import AlertBanner from "../components/AlertBanner";
import ConfirmDialog from "../components/ConfirmDialog";
import EmptyState from "../components/EmptyState";
import LoadingSpinner from "../components/LoadingSpinner";
import { api } from "../services/api";

const PREFERENCES = [
  "Culture",
  "Food",
  "Adventure",
  "Relaxation",
  "Nature",
  "Shopping",
  "Family-friendly",
];

function offsetIsoDate(days) {
  const dt = new Date();
  dt.setDate(dt.getDate() + days);
  return dt.toISOString().slice(0, 10);
}

export default function TripsPage() {
  const [searchParams] = useSearchParams();

  const [trips, setTrips] = useState([]);
  const [loading, setLoading] = useState(true);
  const [creating, setCreating] = useState(false);
  const [error, setError] = useState("");
  const [success, setSuccess] = useState("");

  const [departureCity, setDepartureCity] = useState(
    searchParams.get("departure") || "Hyderabad"
  );
  const [destination, setDestination] = useState(searchParams.get("destination") || "");
  const [startDate, setStartDate] = useState(offsetIsoDate(7));
  const [endDate, setEndDate] = useState(offsetIsoDate(11));
  const [travellers, setTravellers] = useState(2);
  const [budget, setBudget] = useState(searchParams.get("budget") || 1500);
  const [preferences, setPreferences] = useState(["Culture"]);

  const [deleteTarget, setDeleteTarget] = useState(null);
  const [deleting, setDeleting] = useState(false);

  const loadTrips = async () => {
    setLoading(true);
    try {
      const list = await api.listTrips();
      setTrips(list);
    } catch (err) {
      setError(err.message || "Unable to load saved trips.");
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    loadTrips();
  }, []);

  const togglePref = (pref) => {
    setPreferences((prev) =>
      prev.includes(pref) ? prev.filter((item) => item !== pref) : [...prev, pref]
    );
  };

  const handleCreateTrip = async (e) => {
    e.preventDefault();
    setError("");
    setSuccess("");

    if (departureCity.trim().length < 2 || destination.trim().length < 2) {
      setError("Please enter valid departure city and destination names.");
      return;
    }
    if (endDate < startDate) {
      setError("End date must be on or after start date.");
      return;
    }

    setCreating(true);
    try {
      const created = await api.createTrip({
        departure_city: departureCity.trim(),
        destination: destination.trim(),
        start_date: startDate,
        end_date: endDate,
        travellers: Number(travellers),
        budget: Number(budget),
        preferences,
      });
      setTrips((prev) => [created, ...prev]);
      setDestination("");
      setSuccess(`Saved trip to ${created.destination}.`);
    } catch (err) {
      setError(err.message || "Could not create trip.");
    } finally {
      setCreating(false);
    }
  };

  const confirmDelete = async () => {
    if (!deleteTarget) return;
    setDeleting(true);
    try {
      await api.deleteTrip(deleteTarget.id);
      setTrips((prev) => prev.filter((t) => t.id !== deleteTarget.id));
      setSuccess(`Deleted trip to ${deleteTarget.destination}.`);
      setDeleteTarget(null);
    } catch (err) {
      setError(err.message || "Failed to delete trip.");
    } finally {
      setDeleting(false);
    }
  };

  return (
    <div>
      <div className="page-header">
        <div>
          <h1 className="page-title">Saved Trips</h1>
          <p className="page-subtitle">
            Create, view, edit, and manage trips stored in MySQL.
          </p>
        </div>
      </div>

      <AlertBanner type="error" message={error} onDismiss={() => setError("")} />
      <AlertBanner type="success" message={success} onDismiss={() => setSuccess("")} />

      <form onSubmit={handleCreateTrip} className="card" style={{ marginBottom: "1.5rem" }}>
        <h2 style={{ marginTop: 0, fontSize: "1.15rem" }}>Create New Trip</h2>
        <div className="grid grid-3">
          <div className="form-group">
            <label className="form-label" htmlFor="trip-dep">
              Departure City
            </label>
            <input
              id="trip-dep"
              type="text"
              className="form-control"
              value={departureCity}
              onChange={(e) => setDepartureCity(e.target.value)}
              required
            />
          </div>

          <div className="form-group">
            <label className="form-label" htmlFor="trip-dest">
              Destination
            </label>
            <input
              id="trip-dest"
              type="text"
              className="form-control"
              value={destination}
              onChange={(e) => setDestination(e.target.value)}
              placeholder="e.g. Paris, Tokyo, Bali"
              required
            />
          </div>

          <div className="form-group">
            <label className="form-label" htmlFor="trip-budget">
              Budget (USD)
            </label>
            <input
              id="trip-budget"
              type="number"
              min="0"
              className="form-control"
              value={budget}
              onChange={(e) => setBudget(e.target.value)}
            />
          </div>

          <div className="form-group">
            <label className="form-label" htmlFor="trip-start">
              Start Date
            </label>
            <input
              id="trip-start"
              type="date"
              className="form-control"
              value={startDate}
              onChange={(e) => setStartDate(e.target.value)}
              required
            />
          </div>

          <div className="form-group">
            <label className="form-label" htmlFor="trip-end">
              End Date
            </label>
            <input
              id="trip-end"
              type="date"
              className="form-control"
              value={endDate}
              onChange={(e) => setEndDate(e.target.value)}
              required
            />
          </div>

          <div className="form-group">
            <label className="form-label" htmlFor="trip-travellers">
              Travellers
            </label>
            <input
              id="trip-travellers"
              type="number"
              min="1"
              max="20"
              className="form-control"
              value={travellers}
              onChange={(e) => setTravellers(e.target.value)}
            />
          </div>
        </div>

        <div className="form-group" style={{ marginTop: "1rem" }}>
          <span className="form-label">Preferences</span>
          <div className="chip-group">
            {PREFERENCES.map((pref) => (
              <button
                key={pref}
                type="button"
                className={`chip ${preferences.includes(pref) ? "selected" : ""}`}
                onClick={() => togglePref(pref)}
              >
                {pref}
              </button>
            ))}
          </div>
        </div>

        <div style={{ marginTop: "1.1rem" }}>
          <button type="submit" className="btn btn-primary" disabled={creating}>
            {creating ? "Saving..." : "Save Trip"}
          </button>
        </div>
      </form>

      {loading ? (
        <LoadingSpinner message="Loading your saved trips..." />
      ) : trips.length === 0 ? (
        <EmptyState
          title="No saved trips found"
          description="Use the form above to save your first trip, then generate an AI itinerary and attach simulated bookings."
        />
      ) : (
        <div className="grid grid-2">
          {trips.map((trip) => (
            <article key={trip.id} className="card">
              <div style={{ display: "flex", justifyContent: "space-between", alignItems: "flex-start", gap: "0.75rem" }}>
                <div>
                  <h3 style={{ margin: "0 0 0.25rem" }}>
                    {trip.departure_city} to {trip.destination}
                  </h3>
                  <p style={{ margin: "0 0 0.5rem", color: "var(--text-muted)", fontSize: "0.9rem" }}>
                    {trip.start_date} to {trip.end_date} • {trip.travellers} traveller(s) • Budget ${Number(trip.budget).toLocaleString()}
                  </p>
                </div>
                <span className={`badge ${trip.itinerary ? "badge-ai" : "badge-demo"}`}>
                  {trip.itinerary ? "Itinerary Saved" : "No Itinerary"}
                </span>
              </div>

              {trip.preferences?.length > 0 && (
                <p style={{ margin: "0 0 0.9rem", fontSize: "0.85rem", color: "var(--text-muted)" }}>
                  Preferences: {trip.preferences.join(", ")}
                </p>
              )}

              <div style={{ display: "flex", flexWrap: "wrap", gap: "0.5rem" }}>
                <Link to={`/trips/${trip.id}`} className="btn btn-primary btn-sm">
                  View Details & Budget
                </Link>
                <Link to={`/itinerary?tripId=${trip.id}`} className="btn btn-secondary btn-sm">
                  AI Itinerary
                </Link>
                <button
                  type="button"
                  className="btn btn-danger btn-sm"
                  onClick={() => setDeleteTarget(trip)}
                >
                  Delete
                </button>
              </div>
            </article>
          ))}
        </div>
      )}

      <ConfirmDialog
        open={Boolean(deleteTarget)}
        title="Delete Saved Trip"
        message={
          deleteTarget
            ? `Are you sure you want to delete your trip to ${deleteTarget.destination}? All linked bookings for this trip will also be removed.`
            : ""
        }
        confirmLabel="Delete Trip"
        busy={deleting}
        onConfirm={confirmDelete}
        onCancel={() => setDeleteTarget(null)}
      />
    </div>
  );
}
