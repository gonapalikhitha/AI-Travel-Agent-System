# AI Travel Agent System

A full-stack travel planning and simulated booking application built with **React (Vite)**, **Python + FastAPI**, **SQLAlchemy + MySQL**, and **OpenAI API** integration.

> **Important Notice:** Hotel options, transportation options, bookings, and cost breakdowns in this version use simulated demo catalogs and planning estimates. No real payments or live third-party travel reservations are processed.

---

## Features

- **Authentication & Security**
  - User registration, login, and server-side token revocation on logout (`POST /api/auth/logout`).
  - PBKDF2-HMAC-SHA256 salted password hashing (260,000 iterations) and JWT Bearer authentication.
  - Strict ownership enforcement on all private trips, bookings, and budget endpoints.
- **Travel Search & Destination Finder**
  - Recommends destinations based on budget, duration, travel interest, and month with fit scores and estimated costs.
- **AI Itinerary Generation & Refinement**
  - Generates structured day-by-day itineraries via OpenAI (`OPENAI_API_KEY`) with explicit demo fallback mode if the key is unset or the upstream API is unavailable.
  - Supports natural-language AI refinement, manual day-by-day editing, and persistence to MySQL.
  - Includes a context-aware AI travel assistant chat panel.
- **Simulated Hotels, Transportation & Bookings**
  - Browse simulated hotels, route transport (Flight/Train/Bus), and local transit options.
  - Server-side catalog lookup and price validation prevent client-side price tampering.
  - Prevents duplicate active bookings for the same item on a trip and supports booking cancellation.
- **Trip Budget & User Dashboard**
  - Calculates estimated transportation, accommodation, food, activities, total estimated expenses, remaining budget, and cost per traveller.
  - Dashboard analytics sourced directly from persisted MySQL trips and bookings.

---

## Technology Stack

| Layer | Technology |
| --- | --- |
| Frontend | React 18, JavaScript, Vite, React Router DOM, CSS |
| Backend | Python 3.11+, FastAPI, Pydantic, SQLAlchemy, PyJWT |
| Database | MySQL 8.0 (`pymysql` driver) |
| AI | OpenAI Chat Completions API (`openai`) |
| Testing | `pytest`, FastAPI `TestClient` |

---

## Architecture Diagram

```mermaid
flowchart LR
    U["User Browser"] --> R["React + Vite Frontend (port 5173)"]
    R -->|"REST JSON + Bearer JWT"| F["FastAPI Backend (port 8000)"]
    F -->|"SQLAlchemy ORM"| M[("MySQL 8.0 Database")]
    F -->|"HTTPS (API Key on Backend)"| O["OpenAI API"]
```

---

## Project Structure

```text
AI-Travel-Agent-System/
├── backend/
│   ├── app/
│   │   ├── api/
│   │   │   ├── ai.py
│   │   │   ├── auth.py
│   │   │   ├── bookings.py
│   │   │   ├── dashboard.py
│   │   │   ├── travel.py
│   │   │   └── trips.py
│   │   ├── models/
│   │   │   ├── booking.py
│   │   │   ├── revoked_token.py
│   │   │   ├── trip.py
│   │   │   └── user.py
│   │   ├── schemas/
│   │   │   ├── ai.py
│   │   │   ├── auth.py
│   │   │   ├── booking.py
│   │   │   ├── travel.py
│   │   │   └── trip.py
│   │   ├── services/
│   │   │   ├── ai_service.py
│   │   │   ├── booking_service.py
│   │   │   ├── budget_service.py
│   │   │   ├── catalog_data.py
│   │   │   ├── travel_service.py
│   │   │   └── trip_service.py
│   │   ├── auth.py
│   │   ├── config.py
│   │   ├── database.py
│   │   └── main.py
│   ├── tests/
│   │   ├── conftest.py
│   │   ├── test_ai_and_budget.py
│   │   ├── test_auth.py
│   │   ├── test_bookings.py
│   │   └── test_trips.py
│   ├── init_db.sql
│   └── requirements.txt
├── frontend/
│   ├── src/
│   │   ├── components/
│   │   ├── pages/
│   │   ├── services/
│   │   ├── App.jsx
│   │   ├── index.css
│   │   └── main.jsx
│   ├── .env.example
│   ├── index.html
│   ├── package.json
│   └── vite.config.js
├── .env.example
├── .gitignore
└── README.md
```

*(Legacy Streamlit prototype files from the initial version remain in the root directory for reference and are no longer the active frontend.)*

---

## Database Schema (MySQL)

Initialized automatically on backend startup via SQLAlchemy (`init_db()`) or manually using [`backend/init_db.sql`](backend/init_db.sql):

- **`users`**: `id` (PK), `name`, `email` (unique, indexed), `password_hash`, `created_at`
- **`trips`**: `id` (PK), `user_id` (FK -> `users.id`), `departure_city`, `destination` (indexed), `start_date`, `end_date`, `travellers`, `budget`, `preferences` (JSON), `itinerary` (JSON, nullable), `created_at`, `updated_at`
- **`bookings`**: `id` (PK), `user_id` (FK -> `users.id`), `trip_id` (FK -> `trips.id`), `booking_type`, `item_code`, `item_name`, `estimated_amount`, `status`, `details` (JSON, nullable), `created_at`, `updated_at`
- **`revoked_tokens`**: `id` (PK), `jti` (unique, indexed), `expires_at`, `revoked_at`

---

## API Endpoints

### Health & Authentication
- `GET /api/health` — API health check
- `POST /api/auth/register` — Register a new user and return JWT
- `POST /api/auth/login` — Authenticate user and return JWT
- `POST /api/auth/logout` — Revoke current JWT token
- `GET /api/auth/me` — Fetch authenticated user profile

### Travel Search & Simulated Options
- `POST /api/travel/search` — Destination recommendations by budget, days, interest, and month
- `GET /api/travel/hotels?destination=...&max_price=...` — Simulated hotel catalog
- `GET /api/travel/transport?departure_city=...&destination=...&travellers=...` — Simulated route & local transit options

### Trips & Budget (Authenticated)
- `POST /api/trips` — Create trip
- `GET /api/trips` — List authenticated user's trips
- `GET /api/trips/{trip_id}` — Get owned trip details
- `PUT /api/trips/{trip_id}` — Update owned trip
- `DELETE /api/trips/{trip_id}` — Delete owned trip
- `GET /api/trips/{trip_id}/budget` — Calculate estimated budget breakdown

### AI Features (Authenticated)
- `POST /api/ai/itinerary` — Generate day-by-day itinerary (optionally saves to `trip_id`)
- `POST /api/ai/itinerary/edit` — Refine itinerary using natural language
- `POST /api/ai/chat` — Context-aware AI travel assistant

### Bookings & Dashboard (Authenticated)
- `POST /api/bookings` — Create simulated booking with server-side price validation
- `GET /api/bookings` — List user's bookings (optional `?trip_id=...`)
- `GET /api/bookings/{booking_id}` — Get owned booking details
- `POST /api/bookings/{booking_id}/cancel` — Cancel an active booking
- `GET /api/dashboard/summary` — Aggregated trip, booking, and spending metrics

---

## Setup & Installation

### Prerequisites
- Python 3.11+
- Node.js 18+ and npm
- MySQL Server 8.0+

### 1. MySQL Setup
Start MySQL Server and create the database and tables:
```bash
mysql -u root -p < backend/init_db.sql
```

### 2. Environment Variables
Copy the root `.env.example` to `.env` and fill in your local values:
```bash
cp .env.example .env
```
Key variables in `.env`:
- `DATABASE_URL=mysql+pymysql://root:your_mysql_password@localhost:3306/ai_travel_agent`
- `JWT_SECRET_KEY=<long-random-secret>`
- `OPENAI_API_KEY=<your-openai-api-key>` *(optional — if unset, AI endpoints run in explicitly labeled demo fallback mode)*
- `CORS_ORIGINS=http://localhost:5173,http://127.0.0.1:5173`

Also copy `frontend/.env.example` to `frontend/.env` if customizing the API URL:
```bash
cp frontend/.env.example frontend/.env
```

### 3. Backend Installation & Run
```bash
cd backend
python -m venv .venv
# Windows:
.venv\Scripts\activate
# macOS/Linux:
# source .venv/bin/activate

pip install -r requirements.txt
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```
Interactive API documentation is available at `http://localhost:8000/docs`.

### 4. Frontend Installation & Run
```bash
cd frontend
npm install
npm run dev
```
Open `http://localhost:5173` in your browser.

---

## Running Automated Tests

The backend test suite uses `pytest` with an isolated in-memory SQLite database and mocked OpenAI calls:
```bash
cd backend
pytest -v
```

---

## Known Limitations

- Hotel availability, flight/train/bus schedules, and prices are simulated demo data rather than live GDS/vendor feeds.
- No real payment gateway is integrated; bookings are simulated records persisted in MySQL.
- Database schema changes currently use SQLAlchemy `create_all` and `backend/init_db.sql` rather than Alembic migrations.
