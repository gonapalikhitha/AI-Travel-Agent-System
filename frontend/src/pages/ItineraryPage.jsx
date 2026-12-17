import { useEffect, useState } from "react";
import { Link, useSearchParams } from "react-router-dom";
import AlertBanner from "../components/AlertBanner";
import LoadingSpinner from "../components/LoadingSpinner";
import { api } from "../services/api";

const PREFERENCE_OPTIONS = [
  "Culture",
  "Food",
  "Adventure",
  "Relaxation",
  "Nature",
  "Shopping",
  "Family-friendly",
];

function defaultDateOffset(offsetDays) {
  const dt = new Date();
  dt.setDate(dt.getDate() + offsetDays);
  return dt.toISOString().slice(0, 10);
}

export default function ItineraryPage() {
  const [searchParams] = useSearchParams();
  const initialTripId = searchParams.get("tripId") || "";

  const [trips, setTrips] = useState([]);
  const [selectedTripId, setSelectedTripId] = useState(initialTripId);
  const [departureCity, setDepartureCity] = useState("Hyderabad");
  const [destination, setDestination] = useState("Paris");
  const [startDate, setStartDate] = useState(defaultDateOffset(7));
  const [endDate, setEndDate] = useState(defaultDateOffset(10));
  const [travellers, setTravellers] = useState(2);
  const [budget, setBudget] = useState(1800);
  const [preferences, setPreferences] = useState(["Culture", "Food"]);

  const [itinerary, setItinerary] = useState(null);
  const [editPrompt, setEditPrompt] = useState("");
  const [loading, setLoading] = useState(false);
  const [saving, setSaving] = useState(false);
  const [error, setError] = useState("");
  const [success, setSuccess] = useState("");

  // Chatbot state
  const [chatInput, setChatInput] = useState("");
  const [chatHistory, setChatHistory] = useState([]);
  const [chatLoading, setChatLoading] = useState(false);

  useEffect(() => {
    let active = true;
    api
      .listTrips()
      .then((list) => {
        if (!active) return;
        setTrips(list);
        if (initialTripId) {
          const match = list.find((t) => String(t.id) === String(initialTripId));
          if (match) applyTripToForm(match);
        }
      })
      .catch(() => {});
    return () => {
      active = false;
    };
  }, [initialTripId]);

  const applyTripToForm = (trip) => {
    setSelectedTripId(String(trip.id));
    setDepartureCity(trip.departure_city);
    setDestination(trip.destination);
    setStartDate(trip.start_date);
    setEndDate(trip.end_date);
    setTravellers(trip.travellers);
    setBudget(trip.budget);
    setPreferences(trip.preferences || []);
    if (trip.itinerary) {
      setItinerary(trip.itinerary);
    }
  };

  const handleTripSelect = (e) => {
    const id = e.target.value;
    setSelectedTripId(id);
    const match = trips.find((t) => String(t.id) === id);
    if (match) applyTripToForm(match);
  };

  const togglePreference = (pref) => {
    setPreferences((prev) =>
      prev.includes(pref) ? prev.filter((item) => item !== pref) : [...prev, pref]
    );
  };

  const handleGenerate = async (e) => {
    e.preventDefault();
    setError("");
    setSuccess("");
    if (destination.trim().length < 2) {
      setError("Please enter a valid destination.");
      return;
    }
    if (endDate < startDate) {
      setError("End date must be on or after start date.");
      return;
    }
    setLoading(true);
    try {
      const generated = await api.generateItinerary({
        trip_id: selectedTripId ? Number(selectedTripId) : null,
        departure_city: departureCity.trim(),
        destination: destination.trim(),
        start_date: startDate,
        end_date: endDate,
        travellers: Number(travellers),
        budget: Number(budget),
        preferences,
        interests: preferences,
        allow_demo_fallback: true,
      });
      setItinerary(generated);
      setSuccess(
        selectedTripId
          ? "Itinerary generated and saved to your selected trip."
          : "Itinerary generated. Click 'Save as Trip' to store it in MySQL."
      );
    } catch (err) {
      setError(err.message || "Failed to generate itinerary.");
    } finally {
      setLoading(false);
    }
  };

  const handleAiEdit = async (e) => {
    e.preventDefault();
    if (!itinerary) return;
    if (editPrompt.trim().length < 3) {
      setError("Please enter an edit instruction (at least 3 characters).");
      return;
    }
    setError("");
    setSuccess("");
    setLoading(true);
    try {
      const updated = await api.editItinerary({
        trip_id: selectedTripId ? Number(selectedTripId) : null,
        current_itinerary: itinerary,
        edit_request: editPrompt.trim(),
        destination: destination.trim(),
        start_date: startDate,
        end_date: endDate,
        travellers: Number(travellers),
        budget: Number(budget),
        preferences,
        allow_demo_fallback: true,
      });
      setItinerary(updated);
      setEditPrompt("");
      setSuccess("Itinerary updated with your requested changes.");
    } catch (err) {
      setError(err.message || "Unable to update itinerary.");
    } finally {
      setLoading(false);
    }
  };

  const handleDayFieldChange = (dayIndex, field, value) => {
    setItinerary((prev) => {
      if (!prev) return prev;
      const updatedDays = prev.daily_plan.map((day, idx) =>
        idx === dayIndex ? { ...day, [field]: value } : day
      );
      return { ...prev, daily_plan: updatedDays };
    });
  };

  const handleSaveTripAndItinerary = async () => {
    setError("");
    setSuccess("");
    if (departureCity.trim().length < 2 || destination.trim().length < 2) {
      setError("Departure city and destination are required to save a trip.");
      return;
    }
    setSaving(true);
    try {
      if (selectedTripId) {
        const updated = await api.updateTrip(Number(selectedTripId), {
          departure_city: departureCity.trim(),
          destination: destination.trim(),
          start_date: startDate,
          end_date: endDate,
          travellers: Number(travellers),
          budget: Number(budget),
          preferences,
          itinerary,
        });
        setTrips((prev) => prev.map((t) => (t.id === updated.id ? updated : t)));
        setSuccess("Saved changes to existing trip in MySQL.");
      } else {
        const created = await api.createTrip({
          departure_city: departureCity.trim(),
          destination: destination.trim(),
          start_date: startDate,
          end_date: endDate,
          travellers: Number(travellers),
          budget: Number(budget),
          preferences,
          itinerary,
        });
        setTrips((prev) => [created, ...prev]);
        setSelectedTripId(String(created.id));
        setSuccess("Created new saved trip with this itinerary in MySQL.");
      }
    } catch (err) {
      setError(err.message || "Could not save trip.");
    } finally {
      setSaving(false);
    }
  };

  const handleSendChat = async (e) => {
    e.preventDefault();
    if (!chatInput.trim()) return;
    const userMsg = chatInput.trim();
    const nextHistory = [...chatHistory, { role: "user", content: userMsg }];
    setChatHistory(nextHistory);
    setChatInput("");
    setChatLoading(true);
    try {
      const res = await api.chat({
        message: userMsg,
        trip_id: selectedTripId ? Number(selectedTripId) : null,
        destination,
        start_date: startDate,
        end_date: endDate,
        budget: Number(budget),
        preferences,
        itinerary,
        chat_history: nextHistory,
      });
      setChatHistory((prev) => [...prev, { role: "assistant", content: res.reply }]);
    } catch (err) {
      setChatHistory((prev) => [
        ...prev,
        { role: "assistant", content: `Error: ${err.message}` },
      ]);
    } finally {
      setChatLoading(false);
    }
  };

  return (
    <div>
      <div className="page-header">
        <div>
          <h1 className="page-title">AI Itinerary Generator</h1>
          <p className="page-subtitle">
            Generate, edit, and save day-by-day travel itineraries.
          </p>
        </div>
        {selectedTripId && (
          <Link to={`/trips/${selectedTripId}`} className="btn btn-secondary btn-sm">
            Open Trip Details
          </Link>
        )}
      </div>

      <AlertBanner type="error" message={error} onDismiss={() => setError("")} />
      <AlertBanner type="success" message={success} onDismiss={() => setSuccess("")} />

      <form onSubmit={handleGenerate} className="card" style={{ marginBottom: "1.5rem" }}>
        <div className="grid grid-3">
          <div className="form-group">
            <label className="form-label" htmlFor="itin-trip-select">
              Load Saved Trip (Optional)
            </label>
            <select
              id="itin-trip-select"
              className="form-control"
              value={selectedTripId}
              onChange={handleTripSelect}
            >
              <option value="">-- Plan a New Trip --</option>
              {trips.map((t) => (
                <option key={t.id} value={t.id}>
                  #{t.id}: {t.departure_city} to {t.destination} ({t.start_date})
                </option>
              ))}
            </select>
          </div>

          <div className="form-group">
            <label className="form-label" htmlFor="itin-departure">
              Departure City
            </label>
            <input
              id="itin-departure"
              type="text"
              className="form-control"
              value={departureCity}
              onChange={(e) => setDepartureCity(e.target.value)}
              required
            />
          </div>

          <div className="form-group">
            <label className="form-label" htmlFor="itin-destination">
              Destination
            </label>
            <input
              id="itin-destination"
              type="text"
              className="form-control"
              value={destination}
              onChange={(e) => setDestination(e.target.value)}
              required
            />
          </div>

          <div className="form-group">
            <label className="form-label" htmlFor="itin-start">
              Start Date
            </label>
            <input
              id="itin-start"
              type="date"
              className="form-control"
              value={startDate}
              onChange={(e) => setStartDate(e.target.value)}
              required
            />
          </div>

          <div className="form-group">
            <label className="form-label" htmlFor="itin-end">
              End Date
            </label>
            <input
              id="itin-end"
              type="date"
              className="form-control"
              value={endDate}
              onChange={(e) => setEndDate(e.target.value)}
              required
            />
          </div>

          <div className="grid grid-2" style={{ gap: "0.75rem" }}>
            <div className="form-group">
              <label className="form-label" htmlFor="itin-travellers">
                Travellers
              </label>
              <input
                id="itin-travellers"
                type="number"
                min="1"
                max="20"
                className="form-control"
                value={travellers}
                onChange={(e) => setTravellers(e.target.value)}
              />
            </div>

            <div className="form-group">
              <label className="form-label" htmlFor="itin-budget">
                Budget (USD)
              </label>
              <input
                id="itin-budget"
                type="number"
                min="0"
                className="form-control"
                value={budget}
                onChange={(e) => setBudget(e.target.value)}
              />
            </div>
          </div>
        </div>

        <div className="form-group" style={{ marginTop: "1rem" }}>
          <span className="form-label">Interests & Preferences</span>
          <div className="chip-group">
            {PREFERENCE_OPTIONS.map((pref) => (
              <button
                key={pref}
                type="button"
                className={`chip ${preferences.includes(pref) ? "selected" : ""}`}
                onClick={() => togglePreference(pref)}
              >
                {pref}
              </button>
            ))}
          </div>
        </div>

        <div style={{ display: "flex", flexWrap: "wrap", gap: "0.75rem", marginTop: "1.2rem" }}>
          <button type="submit" className="btn btn-primary" disabled={loading}>
            {loading ? "Generating..." : "Generate Itinerary"}
          </button>
          <button
            type="button"
            className="btn btn-secondary"
            onClick={handleSaveTripAndItinerary}
            disabled={saving}
          >
            {saving ? "Saving..." : selectedTripId ? "Save Changes to Trip" : "Save as New Trip"}
          </button>
        </div>
      </form>

      {loading && <LoadingSpinner message="Crafting your day-by-day itinerary..." />}

      {itinerary && !loading && (
        <div className="grid" style={{ gap: "1.25rem" }}>
          {itinerary.warning && <AlertBanner type="warning" message={itinerary.warning} />}
          <AlertBanner type="info" message={itinerary.disclaimer} />

          <div className="card">
            <div style={{ display: "flex", flexWrap: "wrap", justifyContent: "space-between", gap: "0.75rem", alignItems: "center" }}>
              <div>
                <span className={`badge ${itinerary.source === "openai" ? "badge-ai" : "badge-demo"}`}>
                  {itinerary.source === "openai" ? "OpenAI Generated • Estimated" : "Demo Fallback • Estimated"}
                </span>
                <h2 style={{ margin: "0.45rem 0 0.25rem" }}>{itinerary.destination}</h2>
                <p style={{ margin: 0, color: "var(--text-muted)" }}>{itinerary.overview}</p>
              </div>
              <div className="metric-card">
                <div className="metric-label">Estimated Plan Cost</div>
                <div className="metric-value">
                  {itinerary.currency} {Number(itinerary.estimated_total_cost || 0).toLocaleString()}
                </div>
              </div>
            </div>
          </div>

          <div className="grid grid-2">
            {itinerary.daily_plan.map((day, idx) => (
              <div key={day.day} className="card">
                <h3 style={{ marginTop: 0, marginBottom: "0.75rem" }}>
                  Day {day.day}: {day.title}
                </h3>
                <div className="form-grid" style={{ gap: "0.65rem" }}>
                  <div className="form-group">
                    <label className="form-label">Morning</label>
                    <textarea
                      rows={2}
                      className="form-control"
                      value={day.morning}
                      onChange={(e) => handleDayFieldChange(idx, "morning", e.target.value)}
                    />
                  </div>
                  <div className="form-group">
                    <label className="form-label">Afternoon</label>
                    <textarea
                      rows={2}
                      className="form-control"
                      value={day.afternoon}
                      onChange={(e) => handleDayFieldChange(idx, "afternoon", e.target.value)}
                    />
                  </div>
                  <div className="form-group">
                    <label className="form-label">Evening</label>
                    <textarea
                      rows={2}
                      className="form-control"
                      value={day.evening}
                      onChange={(e) => handleDayFieldChange(idx, "evening", e.target.value)}
                    />
                  </div>
                </div>
                {day.places?.length > 0 && (
                  <p style={{ marginBottom: 0, marginTop: "0.75rem", fontSize: "0.86rem", color: "var(--text-muted)" }}>
                    <strong>Places:</strong> {day.places.join(" • ")}
                  </p>
                )}
              </div>
            ))}
          </div>

          <form onSubmit={handleAiEdit} className="card">
            <h3 style={{ marginTop: 0 }}>Refine Itinerary with AI</h3>
            <div style={{ display: "flex", flexWrap: "wrap", gap: "0.75rem" }}>
              <input
                type="text"
                className="form-control"
                style={{ flex: "1 1 280px" }}
                value={editPrompt}
                onChange={(e) => setEditPrompt(e.target.value)}
                placeholder="e.g. Make Day 2 more relaxed and add local street food spots."
              />
              <button type="submit" className="btn btn-primary" disabled={loading}>
                Apply AI Refinement
              </button>
              <button
                type="button"
                className="btn btn-secondary"
                onClick={handleSaveTripAndItinerary}
                disabled={saving}
              >
                {saving ? "Saving..." : "Save Edits to MySQL"}
              </button>
            </div>
          </form>
        </div>
      )}

      {/* AI Travel Assistant */}
      <section className="card" style={{ marginTop: "1.5rem" }}>
        <h3 style={{ marginTop: 0, marginBottom: "0.4rem" }}>AI Travel Assistant</h3>
        <p style={{ marginTop: 0, color: "var(--text-muted)", fontSize: "0.9rem" }}>
          Ask destination, packing, food, or budgeting questions in context of this trip.
        </p>

        {chatHistory.length > 0 && (
          <div style={{ display: "flex", flexDirection: "column", gap: "0.65rem", marginBottom: "1rem", maxHeight: "280px", overflowY: "auto" }}>
            {chatHistory.map((item, index) => (
              <div
                key={index}
                className={`alert ${item.role === "user" ? "alert-info" : "alert-success"}`}
                style={{ marginBottom: 0 }}
              >
                <strong>{item.role === "user" ? "You: " : "Assistant: "}</strong>
                {item.content}
              </div>
            ))}
          </div>
        )}

        <form onSubmit={handleSendChat} style={{ display: "flex", flexWrap: "wrap", gap: "0.65rem" }}>
          <input
            type="text"
            className="form-control"
            style={{ flex: "1 1 260px" }}
            value={chatInput}
            onChange={(e) => setChatInput(e.target.value)}
            placeholder="Ask a question about your destination or budget..."
          />
          <button type="submit" className="btn btn-secondary" disabled={chatLoading}>
            {chatLoading ? "Thinking..." : "Ask Assistant"}
          </button>
        </form>
      </section>
    </div>
  );
}
