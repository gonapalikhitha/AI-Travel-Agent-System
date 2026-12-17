import { useEffect, useState } from "react";
import { Link } from "react-router-dom";
import AlertBanner from "../components/AlertBanner";
import ConfirmDialog from "../components/ConfirmDialog";
import EmptyState from "../components/EmptyState";
import LoadingSpinner from "../components/LoadingSpinner";
import { api } from "../services/api";

export default function BookingsPage() {
  const [bookings, setBookings] = useState([]);
  const [tripsById, setTripsById] = useState({});
  const [statusFilter, setStatusFilter] = useState("all");
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");
  const [success, setSuccess] = useState("");
  const [cancelTarget, setCancelTarget] = useState(null);
  const [cancelling, setCancelling] = useState(false);

  const loadBookings = async () => {
    setLoading(true);
    try {
      const [bookingList, tripList] = await Promise.all([api.listBookings(), api.listTrips()]);
      setBookings(bookingList);
      const map = {};
      tripList.forEach((t) => {
        map[t.id] = t;
      });
      setTripsById(map);
    } catch (err) {
      setError(err.message || "Failed to load booking history.");
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    loadBookings();
  }, []);

  const handleConfirmCancel = async () => {
    if (!cancelTarget) return;
    setCancelling(true);
    setError("");
    try {
      const res = await api.cancelBooking(cancelTarget.id);
      setBookings((prev) =>
        prev.map((b) => (b.id === res.booking.id ? res.booking : b))
      );
      setSuccess(res.message);
      setCancelTarget(null);
    } catch (err) {
      setError(err.message || "Unable to cancel booking.");
    } finally {
      setCancelling(false);
    }
  };

  const filtered = bookings.filter((b) =>
    statusFilter === "all" ? true : b.status === statusFilter
  );

  return (
    <div>
      <div className="page-header">
        <div>
          <h1 className="page-title">Booking History</h1>
          <p className="page-subtitle">
            All simulated hotel and transport bookings stored in your MySQL account.
          </p>
        </div>
        <div className="chip-group">
          {["all", "confirmed", "cancelled"].map((st) => (
            <button
              key={st}
              type="button"
              className={`chip ${statusFilter === st ? "selected" : ""}`}
              onClick={() => setStatusFilter(st)}
            >
              {st.charAt(0).toUpperCase() + st.slice(1)}
            </button>
          ))}
        </div>
      </div>

      <AlertBanner
        type="info"
        message="Note: Bookings shown here are simulated demo records with estimated prices; no live payments or external reservations are processed."
      />
      <AlertBanner type="error" message={error} onDismiss={() => setError("")} />
      <AlertBanner type="success" message={success} onDismiss={() => setSuccess("")} />

      {loading ? (
        <LoadingSpinner message="Loading your booking history..." />
      ) : filtered.length === 0 ? (
        <EmptyState
          title="No bookings match this view"
          description="Browse simulated hotels or transportation options and attach them to one of your saved trips."
          actionLabel="Browse Hotels"
          actionTo="/hotels"
        />
      ) : (
        <div className="card table-wrap">
          <table>
            <thead>
              <tr>
                <th>ID</th>
                <th>Type</th>
                <th>Item</th>
                <th>Trip</th>
                <th>Est. Amount</th>
                <th>Status</th>
                <th>Actions</th>
              </tr>
            </thead>
            <tbody>
              {filtered.map((booking) => {
                const trip = tripsById[booking.trip_id];
                return (
                  <tr key={booking.id}>
                    <td>#{booking.id}</td>
                    <td style={{ textTransform: "capitalize" }}>{booking.booking_type}</td>
                    <td>{booking.item_name}</td>
                    <td>
                      {trip ? (
                        <Link to={`/trips/${trip.id}`} style={{ color: "var(--accent)" }}>
                          {trip.destination} ({trip.start_date})
                        </Link>
                      ) : (
                        `Trip #${booking.trip_id}`
                      )}
                    </td>
                    <td>${Number(booking.estimated_amount).toLocaleString()}</td>
                    <td>
                      <span
                        className={`badge ${
                          booking.status === "cancelled" ? "badge-cancelled" : "badge-confirmed"
                        }`}
                      >
                        {booking.status}
                      </span>
                    </td>
                    <td>
                      {booking.status !== "cancelled" ? (
                        <button
                          type="button"
                          className="btn btn-danger btn-sm"
                          onClick={() => setCancelTarget(booking)}
                        >
                          Cancel Booking
                        </button>
                      ) : (
                        <span style={{ color: "var(--text-muted)", fontSize: "0.84rem" }}>
                          Cancelled
                        </span>
                      )}
                    </td>
                  </tr>
                );
              })}
            </tbody>
          </table>
        </div>
      )}

      <ConfirmDialog
        open={Boolean(cancelTarget)}
        title="Cancel Simulated Booking"
        message={
          cancelTarget
            ? `Cancel booking #${cancelTarget.id} (${cancelTarget.item_name})?`
            : ""
        }
        confirmLabel="Cancel Booking"
        busy={cancelling}
        onConfirm={handleConfirmCancel}
        onCancel={() => setCancelTarget(null)}
      />
    </div>
  );
}
