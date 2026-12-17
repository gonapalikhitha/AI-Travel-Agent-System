import { useEffect, useState } from "react";
import { Link, useNavigate, useSearchParams } from "react-router-dom";
import AlertBanner from "../components/AlertBanner";
import LoadingSpinner from "../components/LoadingSpinner";
import { api } from "../services/api";
import { useAuth } from "../services/authContext";

export default function HotelsPage() {
  const [searchParams] = useSearchParams();
  const navigate = useNavigate();
  const { isAuthenticated } = useAuth();

  const [destination, setDestination] = useState(searchParams.get("destination") || "Paris");
  const [maxPrice, setMaxPrice] = useState("");
  const [hotels, setHotels] = useState([]);
  const [disclaimer, setDisclaimer] = useState("");
  const [trips, setTrips] = useState([]);
  const [selectedTripId, setSelectedTripId] = useState(searchParams.get("tripId") || "");
  const [loading, setLoading] = useState(false);
  const [bookingIdBusy, setBookingIdBusy] = useState("");
  const [error, setError] = useState("");
  const [success, setSuccess] = useState("");

  const fetchHotels = async (destValue, priceLimit) => {
    if (!destValue.trim()) return;
    setError("");
    setLoading(true);
    try {
      const data = await api.getHotels(
        destValue.trim(),
        priceLimit ? Number(priceLimit) : undefined
      );
      setHotels(data.hotels);
      setDisclaimer(data.disclaimer);
    } catch (err) {
      setError(err.message || "Could not load hotel options.");
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchHotels(destination, maxPrice);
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
    if (destination.trim().length < 2) {
      setError("Please enter a valid destination city.");
      return;
    }
    fetchHotels(destination, maxPrice);
  };

  const handleBookHotel = async (hotel) => {
    setError("");
    setSuccess("");
    if (!isAuthenticated) {
      navigate("/login", { state: { from: "/hotels" } });
      return;
    }
    if (!selectedTripId) {
      setError("Please create or select a saved trip before booking a hotel.");
      return;
    }
    setBookingIdBusy(hotel.id);
    try {
      const booking = await api.createBooking({
        trip_id: Number(selectedTripId),
        booking_type: "hotel",
        item_id: hotel.id,
      });
      setSuccess(
        `Simulated hotel booking confirmed: ${booking.item_name} ($${booking.estimated_amount}).`
      );
    } catch (err) {
      setError(err.message || "Failed to create hotel booking.");
    } finally {
      setBookingIdBusy("");
    }
  };

  return (
    <div>
      <div className="page-header">
        <div>
          <h1 className="page-title">Hotel Results</h1>
          <p className="page-subtitle">
            Browse simulated hotel options and attach stays to your saved trips.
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
      {disclaimer && <AlertBanner type="info" message={disclaimer} />}

      <form onSubmit={handleSearch} className="card" style={{ marginBottom: "1.5rem" }}>
        <div className="grid grid-3">
          <div className="form-group">
            <label className="form-label" htmlFor="hotel-dest">
              Destination City
            </label>
            <input
              id="hotel-dest"
              type="text"
              className="form-control"
              value={destination}
              onChange={(e) => setDestination(e.target.value)}
              placeholder="e.g. Paris, Tokyo, Goa"
              required
            />
          </div>

          <div className="form-group">
            <label className="form-label" htmlFor="hotel-max-price">
              Max Price / Night (USD, Optional)
            </label>
            <input
              id="hotel-max-price"
              type="number"
              min="20"
              className="form-control"
              value={maxPrice}
              onChange={(e) => setMaxPrice(e.target.value)}
              placeholder="No limit"
            />
          </div>

          {isAuthenticated ? (
            <div className="form-group">
              <label className="form-label" htmlFor="hotel-trip">
                Attach Booking to Trip
              </label>
              <select
                id="hotel-trip"
                className="form-control"
                value={selectedTripId}
                onChange={(e) => setSelectedTripId(e.target.value)}
              >
                <option value="">-- Select a Trip --</option>
                {trips.map((t) => (
                  <option key={t.id} value={t.id}>
                    #{t.id}: {t.destination} ({t.start_date} to {t.end_date})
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

        <div style={{ marginTop: "1rem" }}>
          <button type="submit" className="btn btn-primary" disabled={loading}>
            {loading ? "Searching..." : "Search Hotels"}
          </button>
        </div>
      </form>

      {loading && <LoadingSpinner message="Loading simulated hotel options..." />}

      {!loading && hotels.length > 0 && (
        <div className="grid grid-3">
          {hotels.map((hotel) => (
            <article key={hotel.id} className="card" style={{ display: "flex", flexDirection: "column", justifyContent: "space-between" }}>
              <div>
                <img src={hotel.image_url} alt={hotel.name} className="card-img" />
                <span className="badge badge-demo">Simulated Hotel</span>
                <h3 style={{ margin: "0.55rem 0 0.25rem" }}>{hotel.name}</h3>
                <p style={{ margin: "0 0 0.5rem", color: "var(--text-muted)", fontSize: "0.9rem" }}>
                  {hotel.location} • Rating {hotel.rating}/5
                </p>
                <p style={{ margin: "0 0 0.75rem", fontSize: "0.86rem", color: "var(--text-muted)" }}>
                  {hotel.amenities.join(" • ")}
                </p>
              </div>
              <div>
                <div style={{ fontSize: "1.2rem", fontWeight: 800, marginBottom: "0.75rem" }}>
                  ${hotel.price_per_night} <span style={{ fontSize: "0.85rem", fontWeight: 500, color: "var(--text-muted)" }}>/ night (est.)</span>
                </div>
                <button
                  type="button"
                  className="btn btn-primary"
                  style={{ width: "100%" }}
                  disabled={bookingIdBusy === hotel.id}
                  onClick={() => handleBookHotel(hotel)}
                >
                  {bookingIdBusy === hotel.id ? "Booking..." : "Create Simulated Booking"}
                </button>
              </div>
            </article>
          ))}
        </div>
      )}
    </div>
  );
}
