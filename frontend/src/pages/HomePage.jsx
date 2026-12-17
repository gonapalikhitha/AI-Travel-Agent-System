import { Link } from "react-router-dom";
import { useAuth } from "../services/authContext";

const HIGHLIGHTS = [
  {
    title: "Smart Destination Finder",
    description:
      "Compare destinations by budget, trip duration, travel interest, and seasonal fit.",
    to: "/search",
    cta: "Explore Destinations",
  },
  {
    title: "AI Day-by-Day Itineraries",
    description:
      "Generate, customize, edit, and persist day-wise travel plans to your MySQL account.",
    to: "/itinerary",
    cta: "Plan with AI",
  },
  {
    title: "Simulated Hotel & Transport Booking",
    description:
      "Browse simulated stays and route options with server-verified pricing and budget tracking.",
    to: "/hotels",
    cta: "Browse Stays",
  },
  {
    title: "Live Budget & Booking History",
    description:
      "Track estimated food, activities, accommodation, transport, and remaining budget per trip.",
    to: "/dashboard",
    cta: "Open Dashboard",
  },
];

export default function HomePage() {
  const { isAuthenticated, user } = useAuth();

  return (
    <div>
      <section className="hero">
        <h1>Plan, Customize, and Manage Every Trip in One Place</h1>
        <p>
          Full-stack AI Travel Agent powered by React, FastAPI, MySQL, and OpenAI.
          Discover destinations, generate editable itineraries, and manage simulated
          bookings with live budget calculations.
        </p>
        <div style={{ display: "flex", flexWrap: "wrap", gap: "0.75rem" }}>
          {isAuthenticated ? (
            <>
              <Link to="/trips" className="btn btn-primary">
                Manage My Trips
              </Link>
              <Link to="/itinerary" className="btn btn-secondary">
                Generate AI Itinerary
              </Link>
              <Link to="/dashboard" className="btn btn-secondary">
                View Dashboard ({user?.name})
              </Link>
            </>
          ) : (
            <>
              <Link to="/register" className="btn btn-primary">
                Create Free Account
              </Link>
              <Link to="/login" className="btn btn-secondary">
                Sign In
              </Link>
              <Link to="/search" className="btn btn-secondary">
                Try Travel Search
              </Link>
            </>
          )}
        </div>
      </section>

      <section className="grid grid-2">
        {HIGHLIGHTS.map((item) => (
          <article key={item.title} className="card" style={{ display: "flex", flexDirection: "column", justifyContent: "space-between", gap: "1rem" }}>
            <div>
              <h2 style={{ marginTop: 0, marginBottom: "0.45rem", fontSize: "1.2rem" }}>
                {item.title}
              </h2>
              <p style={{ margin: 0, color: "var(--text-muted)" }}>{item.description}</p>
            </div>
            <div>
              <Link to={item.to} className="btn btn-secondary btn-sm">
                {item.cta}
              </Link>
            </div>
          </article>
        ))}
      </section>
    </div>
  );
}
