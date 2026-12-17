const API_BASE_URL = (
  import.meta.env.VITE_API_BASE_URL || "http://localhost:8000"
).replace(/\/+$/, "");

const TOKEN_STORAGE_KEY = "ai_travel_token";

export function getStoredToken() {
  return localStorage.getItem(TOKEN_STORAGE_KEY);
}

export function setStoredToken(token) {
  if (token) {
    localStorage.setItem(TOKEN_STORAGE_KEY, token);
  } else {
    localStorage.removeItem(TOKEN_STORAGE_KEY);
  }
}

export class ApiError extends Error {
  constructor(message, status = 0) {
    super(message);
    this.name = "ApiError";
    this.status = status;
  }
}

async function request(path, { method = "GET", body, token } = {}) {
  const headers = {};
  if (body !== undefined) {
    headers["Content-Type"] = "application/json";
  }
  const activeToken = token ?? getStoredToken();
  if (activeToken) {
    headers.Authorization = `Bearer ${activeToken}`;
  }

  let response;
  try {
    response = await fetch(`${API_BASE_URL}${path}`, {
      method,
      headers,
      body: body !== undefined ? JSON.stringify(body) : undefined,
    });
  } catch {
    throw new ApiError(
      "Unable to reach the backend API. Make sure FastAPI is running on " + API_BASE_URL,
      0
    );
  }

  if (response.status === 204) {
    return null;
  }

  let payload = null;
  try {
    payload = await response.json();
  } catch {
    payload = null;
  }

  if (!response.ok) {
    const detail =
      typeof payload?.detail === "string"
        ? payload.detail
        : Array.isArray(payload?.detail)
          ? payload.detail.map((item) => item.msg || JSON.stringify(item)).join("; ")
          : `Request failed (${response.status})`;
    throw new ApiError(detail, response.status);
  }

  return payload;
}

export const api = {
  // Auth
  register: (data) => request("/api/auth/register", { method: "POST", body: data }),
  login: (data) => request("/api/auth/login", { method: "POST", body: data }),
  logout: () => request("/api/auth/logout", { method: "POST" }),
  me: () => request("/api/auth/me"),

  // Travel Search & Options
  searchTravel: (data) => request("/api/travel/search", { method: "POST", body: data }),
  getHotels: (destination, maxPrice) => {
    const params = new URLSearchParams({ destination });
    if (maxPrice) params.set("max_price", String(maxPrice));
    return request(`/api/travel/hotels?${params.toString()}`);
  },
  getTransport: (departureCity, destination, travellers = 1) => {
    const params = new URLSearchParams({
      departure_city: departureCity,
      destination,
      travellers: String(travellers),
    });
    return request(`/api/travel/transport?${params.toString()}`);
  },

  // Trips
  listTrips: () => request("/api/trips"),
  createTrip: (data) => request("/api/trips", { method: "POST", body: data }),
  getTrip: (tripId) => request(`/api/trips/${tripId}`),
  updateTrip: (tripId, data) => request(`/api/trips/${tripId}`, { method: "PUT", body: data }),
  deleteTrip: (tripId) => request(`/api/trips/${tripId}`, { method: "DELETE" }),
  getTripBudget: (tripId) => request(`/api/trips/${tripId}/budget`),

  // AI
  generateItinerary: (data) => request("/api/ai/itinerary", { method: "POST", body: data }),
  editItinerary: (data) => request("/api/ai/itinerary/edit", { method: "POST", body: data }),
  chat: (data) => request("/api/ai/chat", { method: "POST", body: data }),

  // Bookings
  listBookings: (tripId) => {
    const query = tripId ? `?trip_id=${tripId}` : "";
    return request(`/api/bookings${query}`);
  },
  createBooking: (data) => request("/api/bookings", { method: "POST", body: data }),
  cancelBooking: (bookingId) => request(`/api/bookings/${bookingId}/cancel`, { method: "POST" }),

  // Dashboard
  getDashboardSummary: () => request("/api/dashboard/summary"),
};
