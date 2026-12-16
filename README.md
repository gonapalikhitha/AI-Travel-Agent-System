# 🌍 AI Travel Agent System

An AI-powered travel planning platform built with **Python, Streamlit, and OpenAI** that helps users discover destinations, generate personalized itineraries, compare travel options, manage bookings, and get travel assistance through an AI chatbot.

---

## ✨ Overview

Planning a trip often requires switching between multiple platforms for destinations, transportation, hotels, itineraries, and bookings.

The **AI Travel Agent System** brings these capabilities together into a single application.

Users can:

- 🎯 Discover suitable travel destinations
- 🗺️ Generate personalized travel itineraries
- 🚆 Compare transportation options
- 🏨 Explore and compare hotels
- 💳 Simulate bookings and payments
- 📊 Track travel and booking activity
- 🤖 Interact with an AI travel assistant

---

## 🚀 Key Features

### 🔐 Authentication

- User registration and login
- Session management
- Persistent user data
- Protected application pages

### 🎯 Smart Destination Finder

Users provide:

- 💰 Travel budget
- 📅 Trip duration
- 🌍 Travel interest
- 🗓️ Travel month

The system provides:

- Recommended destination
- Estimated trip cost
- Trip score
- Budget fit
- Weather fit
- Activity match
- Comfort score

### 🗺️ AI Travel Planning

- Personalized itinerary generation
- Day-wise travel recommendations
- AI-powered travel suggestions
- Destination-based planning

### 🚆 Transportation

Users can explore different transportation options, including:

- ✈️ Flights
- 🚆 Trains
- 🚌 Buses
- 🚗 Local transportation

Each option can display information such as:

- Provider
- Route
- Transportation type
- Price
- Travel details

### 🏨 Hotel Recommendations

The hotel module provides:

- Hotel recommendations
- Ratings
- Locations
- Amenities
- Price per night
- Hotel comparison
- Hotel selection

### 💳 Booking & Payment

The application includes a simulated booking workflow:

- Booking summary
- Selected hotel and transport
- Payment simulation
- Booking confirmation

> **Note:** The current version uses simulated/mock booking and payment functionality.

### 📊 Dashboard

The dashboard provides an overview of:

- Travel activity
- Booking information
- User activity
- Travel statistics

### 🤖 AI Travel Assistant

The AI chatbot provides:

- Travel guidance
- Destination information
- Trip planning assistance
- Context-aware travel suggestions

---

## 🎯 Smart Destination Finder

One of the main features of the application is the **Smart Destination Finder**.

Instead of requiring users to choose a destination first, the system starts with their travel preferences.

### User Inputs

```text
Budget
Trip Duration
Travel Interest
Travel Month
```

### Recommendation Output

```text
Recommended Destination
Estimated Cost
Trip Score
Budget Fit
Weather Fit
Activity Match
Comfort
```

This helps users evaluate potential destinations before moving to the detailed trip-planning stage.

---

## 🛠️ Tech Stack

| Technology | Purpose |
|---|---|
| Python | Application logic and backend processing |
| Streamlit | Web application and user interface |
| OpenAI API | AI-powered travel features |
| Pandas | Data processing |
| JSON | Data storage and mock data |
| HTML/CSS | UI customization |
| Git & GitHub | Version control |

---

## 🏗️ Application Architecture

```text
                    ┌──────────────────────┐
                    │       Streamlit      │
                    │      User Interface  │
                    └──────────┬───────────┘
                               │
              ┌────────────────┼────────────────┐
              │                │                │
              ▼                ▼                ▼
       Smart Destination   Trip Planner      Dashboard
              │                │                │
              └────────────────┼────────────────┘
                               │
                               ▼
                    ┌──────────────────────┐
                    │   Application Logic  │
                    │      & Services      │
                    └──────────┬───────────┘
                               │
                ┌──────────────┼──────────────┐
                ▼              ▼              ▼
             OpenAI        Mock Data       Storage
               API         Services         / JSON
```

---

## 📁 Project Structure

```text
AI-Travel-Agent-System/
│
├── app.py
│
├── modules/
│   ├── auth_ui.py
│   ├── booking_ui.py
│   ├── chatbot_ui.py
│   ├── dashboard_ui.py
│   ├── hotel_ui.py
│   ├── itinerary_ui.py
│   ├── payment_ui.py
│   ├── smart_destination_ui.py
│   ├── transport_ui.py
│   └── trip_input_ui.py
│
├── services/
│   └── mock_backend/
│
├── data/
│
├── utils/
│
├── requirements.txt
│
├── .env
│
└── README.md
```

---

## ⚙️ Installation

### 1. Clone the repository

```bash
git clone https://github.com/gonapalikhitha/AI-Travel-Agent-System.git
```

### 2. Navigate to the project

```bash
cd AI-Travel-Agent-System
```

### 3. Create a virtual environment

```bash
python -m venv .venv
```

### 4. Activate the virtual environment

#### Windows

```bash
.venv\Scripts\activate
```

#### Linux / macOS

```bash
source .venv/bin/activate
```

### 5. Install dependencies

```bash
pip install -r requirements.txt
```

---

## 🔑 Environment Variables

Create a `.env` file in the project root:

```env
OPENAI_API_KEY=your_openai_api_key
```

**Do not commit your `.env` file or API keys to GitHub.**

---

## ▶️ Run the Application

Start the Streamlit application with:

```bash
streamlit run app.py
```

The application will open in your browser.

---

## 📸 Application Screenshots

### 🔐 Login

Authentication interface for user registration and login.

### 🎯 Smart Destination Finder

Destination recommendation based on budget, duration, interest, and travel month.

### 🗺️ Trip Planner

Personalized trip planning and itinerary generation.

### 🚆 Transportation

Transportation recommendations with route and pricing information.

### 🏨 Hotels

Hotel recommendations with ratings, amenities, and pricing.

### 📊 Dashboard

Overview of travel and booking activity.

### 🤖 AI Travel Assistant

AI-powered travel guidance and destination assistance.

---

## 💡 Project Highlights

- 🎯 Preference-based destination recommendation
- 🗺️ Personalized itinerary generation
- 🚆 Multi-modal transportation recommendations
- 🏨 Hotel recommendation and comparison
- 💳 End-to-end simulated booking workflow
- 📊 Interactive travel dashboard
- 🤖 AI-powered travel assistant
- 🔐 User authentication and session management
- 🌙 Responsive dark-themed interface

---

## 🔮 Future Enhancements

The project can be extended with:

- ✈️ Real-time flight APIs
- 🏨 Real hotel booking APIs
- 🌦️ Live weather API integration
- 📍 Maps and location services
- 💰 Travel expense prediction
- 🌐 Multi-language support
- 🧠 Advanced recommendation models
- 💳 Real payment gateway integration
- 📱 Mobile-friendly deployment
- ☁️ Cloud database and deployment

---

## 👨‍💻 Author

**Likhitha Gonapa**

B.Tech Computer Science Engineering

---

## ⭐ Support

If you find this project useful, consider giving the repository a ⭐ on GitHub.
