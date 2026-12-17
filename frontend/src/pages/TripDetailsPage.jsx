import { useEffect, useState } from "react";
import { Link, useNavigate, useParams } from "react-router-dom";
import AlertBanner from "../components/AlertBanner";
import ConfirmDialog from "../components/ConfirmDialog";
import LoadingSpinner from "../components/LoadingSpinner";
import { api } from "../services/api";

export default function TripDetailsPage() {
  const { tripId } = useParams();
  const navigate = useNavigate();

  const [trip, setTrip] = useState(null);
  const [bookings, setBookings] = useState([]);
  const [budgetInfo, setBudgetInfo] = useState(null);
  const [loading, setLoading] = useState(true);
  const [saving, setSaving] = useState(false);
  const [error, setError] = useState("");
  const [success, setSuccess] = useState("");

  // Editable fields
  const [departureCity, setDepartureCity] = useState("");
  const [destination, setDestination] = useState("");
  const [startDate, setStartDate] = useState("");
  const [endDate, setEndDate] = useState("");
  const [travellers, setTravellers] = useState(1);
  const [budget, setBudget] = useState(0);

  const [deleteConfirm, setDeleteConfirm] = useState(false);
  const [deleting, setDeleting] = useState(false);
  const [cancelTarget, setCancelTarget] = useState(null);
  const [cancelling, setCancelling] = useState(false);

  const loadAll = async () => {
    setLoading(true);
    setError("");
    try {
      const [tripData, bookingList, budgetData] = await Promise.all([
        api.getTrip(tripId),
        api.listBookings(tripId),
        api.getTripBudget(tripId),
      ]);
      setTrip(tripData);
      setDepartureCity(tripData.departure_city);
      setDestination(tripData.destination);
      setStartDate(tripData.start_date);
      setEndDate(tripData.end_date);
      setTravellers(tripData.travellers);
      setBudget(tripData.budget);
      setBookings(bookingList);
      setBudgetInfo(budgetData);
    } catch (err) {
      setError(err.message || "Unable to load trip details.");
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    loadAll();
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [tripId]);

  const handleUpdateTrip = async (e) => {
    e.preventDefault();
    setError("");
    setSuccess("");
    if (endDate < startDate) {
      setError("End date must be on or after start date.");
      return;
    }
    setSaving(true);
    try {
      const updated = await api.updateTrip(tripId, {
        departure_city: departureCity.trim(),
        destination: destination.trim(),
        start_date: startDate,
        end_date: endDate,
        travellers: Number(travellers),
        budget: Number(budget),
      });
      setTrip(updated);
      const freshBudget = await api.getTripBudget(tripId);
      setBudgetInfo(freshBudget);
      setSuccess("Trip details updated in MySQL.");
    } catch (err) {
      setError(err.message || "Failed to update trip.");
    } finally {
      setSaving(false);
    }
  };

  const handleDeleteTrip = async () => {
    setDeleting(true);
    try {
      await api.deleteTrip(tripId);
      navigate("/trips", { replace: true });
    } catch (err) {
      setError(err.message || "Failed to delete trip.");
      setDeleting(false);
    }
  };

  const handleCancelBooking = async () => {
    if (!cancelTarget) return;
    setCancelling(true);
    try {
      const res = await api.cancelBooking(cancelTarget.id);
      setBookings((prev) =>
        prev.map((b) => (b.id === res.booking.id ? res.booking : b))
      );
      const freshBudget = await api.getTripBudget(tripId);
      setBudgetInfo(freshBudget);
      setSuccess(res.message);
      setCancelTarget(null);
    } catch (err) {
      setError(err.message || "Could not cancel booking.");
    } finally {
      setCancelling(false);
    }
  };

  if (loading) {
    return <LoadingSpinner message="Loading trip details and budget..." />;
  }

  if (!trip) {
    return (
      <div>
        <AlertBanner type="error" message={error || "Trip not found."} />
        <Link to="/trips" className="btn btn-secondary">
          Back to Saved Trips
        </Link>
      </div>
    );
  }

  return (
    <div>
      <div className="page-header">
        <div>
          <h1 className="page-title">
            {trip.departure_city} to {trip.destination}
          </h1>
          <p className="page-subtitle">
            {trip.start_date} to {trip.end_date} • {trip.travellers} traveller(s)
          </p>
        </div>
        <div style={{ display: "flex", flexWrap: "wrap", gap: "0.5rem" }}>
          <Link to={`/itinerary?tripId=${trip.id}`} className="btn btn-primary btn-sm">
            {trip.itinerary ? "Edit AI Itinerary" : "Generate AI Itinerary"}
          </Link>
          <Link
            to={`/hotels?destination=${encodeURIComponent(trip.destination)}&tripId=${trip.id}`}
            className="btn btn-secondary btn-sm"
          >
            Add Hotel
          </Link>
          <Link
            to={`/transport?departure=${encodeURIComponent(
              trip.departure_city
            )}&destination=${encodeURIComponent(trip.destination)}&tripId=${trip.id}`}
            className="btn btn-secondary btn-sm"
          >
            Add Transport
          </Link>
          <button
            type="button"
            className="btn btn-danger btn-sm"
            onClick={() => setDeleteConfirm(true)}
          >
            Delete Trip
          </button>
        </div>
      </div>

      <AlertBanner type="error" message={error} onDismiss={() => setError("")} />
      <AlertBanner type="success" message={success} onDismiss={() => setSuccess("")} />

      <div className="grid grid-2" style={{ marginBottom: "1.5rem" }}>
        <form onSubmit={handleUpdateTrip} className="card">
          <h2 style={{ marginTop: 0, fontSize: "1.15rem" }}>Edit Trip Settings</h2>
          <div className="form-grid">
            <div className="grid grid-2">
              <div className="form-group">
                <label className="form-label">Departure City</label>
                <input
                  type="text"
                  className="form-control"
                  value={departureCity}
                  onChange={(e) => setDepartureCity(e.target.value)}
                  required
                />
              </div>
              <div className="form-group">
                <label className="form-label">Destination</label>
                <input
                  type="text"
                  className="form-control"
                  value={destination}
                  onChange={(e) => setDestination(e.target.value)}
                  required
                />
              </div>
            </div>

            <div className="grid grid-2">
              <div className="form-group">
                <label className="form-label">Start Date</label>
                <input
                  type="date"
                  className="form-control"
                  value={startDate}
                  onChange={(e) => setStartDate(e.target.value)}
                  required
                />
              </div>
              <div className="form-group">
                <label className="form-label">End Date</label>
                <input
                  type="date"
                  className="form-control"
                  value={endDate}
                  onChange={(e) => setEndDate(e.target.value)}
                  required
                />
              </div>
            </div>

            <div className="grid grid-2">
              <div className="form-group">
                <label className="form-label">Travellers</label>
                <input
                  type="number"
                  min="1"
                  max="20"
                  className="form-control"
                  value={travellers}
                  onChange={(e) => setTravellers(e.target.value)}
                />
              </div>
              <div className="form-group">
                <label className="form-label">Budget (USD)</label>
                <input
                  type="number"
                  min="0"
                  className="form-control"
                  value={budget}
                  onChange={(e) => setBudget(e.target.value)}
                />
              </div>
            </div>

            <button type="submit" className="btn btn-primary" disabled={saving}>
              {saving ? "Saving..." : "Update Trip"}
            </button>
          </div>
        </form>

        {budgetInfo && (
          <section className="card">
            <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center", marginBottom: "0.75rem" }}>
              <h2 style={{ margin: 0, fontSize: "1.15rem" }}>Estimated Trip Budget</h2>
              <span className="badge badge-demo">Estimated</span>
            </div>
            <div className="grid grid-2" style={{ gap: "0.75rem", marginBottom: "0.9rem" }}>
              <div className="metric-card">
                <div className="metric-label">Transportation</div>
                <div className="metric-value" style={{ fontSize: "1.2rem" }}>
                  ${budgetInfo.transportation.toLocaleString()}
                </div>
              </div>
              <div className="metric-card">
                <div className="metric-label">Accommodation</div>
                <div className="metric-value" style={{ fontSize: "1.2rem" }}>
                  ${budgetInfo.accommodation.toLocaleString()}
                </div>
              </div>
              <div className="metric-card">
                <div className="metric-label">Food ({budgetInfo.days}d)</div>
                <div className="metric-value" style={{ fontSize: "1.2rem" }}>
                  ${budgetInfo.food.toLocaleString()}
                </div>
              </div>
              <div className="metric-card">
                <div className="metric-label">Activities</div>
                <div className="metric-value" style={{ fontSize: "1.2rem" }}>
                  ${budgetInfo.activities.toLocaleString()}
                </div>
              </div>
            </div>

            <div className="metric-card" style={{ marginBottom: "0.75rem" }}>
              <div style={{ display: "flex", justifyContent: "space-between" }}>
                <span>Total Estimated Expenses</span>
                <strong>${budgetInfo.total_estimated_expenses.toLocaleString()}</strong>
              </div>
              <div style={{ display: "flex", justifyContent: "space-between", marginTop: "0.35rem" }}>
                <span>Remaining Budget</span>
                <strong style={{ color: budgetInfo.remaining_budget >= 0 ? "#86efac" : "#fca5a5" }}>
                  ${budgetInfo.remaining_budget.toLocaleString()}
                </strong>
              </div>
              <div style={{ display: "flex", justifyContent: "space-between", marginTop: "0.35rem" }}>
                <span>Estimated Cost / Traveller</span>
                <strong>${budgetInfo.estimated_cost_per_traveller.toLocaleString()}</strong>
              </div>
            </div>
            <p style={{ margin: 0, fontSize: "0.8rem", color: "var(--text-muted)" }}>
              {budgetInfo.disclaimer}
            </p>
          </section>
        )}
      </div>

      {/* Linked Bookings */}
      <section className="card" style={{ marginBottom: "1.5rem" }}>
        <h2 style={{ marginTop: 0, fontSize: "1.15rem" }}>Trip Bookings</h2>
        {bookings.length === 0 ? (
          <p style={{ color: "var(--text-muted)", marginBottom: 0 }}>
            No simulated bookings attached to this trip yet.
          </p>
        ) : (
          <div className="table-wrap">
            <table>
              <thead>
                <tr>
                  <th>Type</th>
                  <th>Item</th>
                  <th>Est. Amount</th>
                  <th>Status</th>
                  <th>Action</th>
                </tr>
              </thead>
              <tbody>
                {bookings.map((b) => (
                  <tr key={b.id}>
                    <td style={{ textTransform: "capitalize" }}>{b.booking_type}</td>
                    <td>{b.item_name}</td>
                    <td>${Number(b.estimated_amount).toLocaleString()}</td>
                    <td>
                      <span
                        className={`badge ${
                          b.status === "cancelled" ? "badge-cancelled" : "badge-confirmed"
                        }`}
                      >
                        {b.status}
                      </span>
                    </td>
                    <td>
                      {b.status !== "cancelled" ? (
                        <button
                          type="button"
                          className="btn btn-danger btn-sm"
                          onClick={() => setCancelTarget(b)}
                        >
                          Cancel
                        </button>
                      ) : (
                        <span style={{ color: "var(--text-muted)" }}>Cancelled</span>
                      )}
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        )}
      </section>

      {/* Saved Itinerary */}
      <section className="card">
        <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center", marginBottom: "0.85rem" }}>
          <h2 style={{ margin: 0, fontSize: "1.15rem" }}>Saved Itinerary</h2>
          <Link to={`/itinerary?tripId=${trip.id}`} className="btn btn-secondary btn-sm">
            Edit in AI Planner
          </Link>
        </div>

        {trip.itinerary?.daily_plan?.length ? (
          <div>
            <p style={{ color: "var(--text-muted)" }}>{trip.itinerary.overview}</p>
            <div className="grid grid-2">
              {trip.itinerary.daily_plan.map((day) => (
                <div key={day.day} className="metric-card">
                  <h3 style={{ marginTop: 0, marginBottom: "0.45rem", fontSize: "1rem" }}>
                    Day {day.day}: {day.title}
                  </h3>
                  <p style={{ margin: "0.25rem 0", fontSize: "0.88rem" }}>
                    <strong>Morning:</strong> {day.morning}
                  </p>
                  <p style={{ margin: "0.25rem 0", fontSize: "0.88rem" }}>
                    <strong>Afternoon:</strong> {day.afternoon}
                  </p>
                  <p style={{ margin: "0.25rem 0", fontSize: "0.88rem" }}>
                    <strong>Evening:</strong> {day.evening}
                  </p>
                </div>
              ))}
            </div>
          </div>
        ) : (
          <p style={{ color: "var(--text-muted)", marginBottom: 0 }}>
            No itinerary saved for this trip yet. Click "Generate AI Itinerary" to build one.
          </p>
        )}
      </section>

      <ConfirmDialog
        open={deleteConfirm}
        title="Delete Trip"
        message={`Delete your trip to ${trip.destination} and all associated bookings?`}
        confirmLabel="Delete Trip"
        busy={deleting}
        onConfirm={handleDeleteTrip}
        onCancel={() => setDeleteConfirm(false)}
      />

      <ConfirmDialog
        open={Boolean(cancelTarget)}
        title="Cancel Simulated Booking"
        message={
          cancelTarget ? `Cancel booking for ${cancelTarget.item_name}?` : ""
        }
        confirmLabel="Cancel Booking"
        busy={cancelling}
        onConfirm={handleCancelBooking}
        onCancel={() => setCancelTarget(null)}
      />
    </div>
  );
}
