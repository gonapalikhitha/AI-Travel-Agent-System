"""Static and deterministic simulated travel catalog reused from existing data/mock_data.py."""
from __future__ import annotations

import hashlib
from copy import deepcopy
from typing import Any

DESTINATION_CURRENCY_MAP: dict[str, tuple[str, int]] = {
    "india": ("INR", 4000),
    "delhi": ("INR", 4000),
    "mumbai": ("INR", 5000),
    "goa": ("INR", 3500),
    "jaipur": ("INR", 3000),
    "bangalore": ("INR", 4500),
    "hyderabad": ("INR", 4000),
    "kerala": ("INR", 3500),
    "agra": ("INR", 3000),
    "varanasi": ("INR", 2500),
    "nepal": ("NPR", 5000),
    "kathmandu": ("NPR", 5000),
    "sri lanka": ("LKR", 12000),
    "colombo": ("LKR", 12000),
    "japan": ("JPY", 15000),
    "tokyo": ("JPY", 18000),
    "osaka": ("JPY", 14000),
    "kyoto": ("JPY", 13000),
    "south korea": ("KRW", 120000),
    "seoul": ("KRW", 130000),
    "thailand": ("THB", 3000),
    "bangkok": ("THB", 3500),
    "phuket": ("THB", 4000),
    "bali": ("IDR", 800000),
    "indonesia": ("IDR", 700000),
    "vietnam": ("VND", 800000),
    "singapore": ("SGD", 250),
    "malaysia": ("MYR", 400),
    "dubai": ("AED", 600),
    "uae": ("AED", 600),
    "turkey": ("TRY", 3000),
    "istanbul": ("TRY", 3500),
    "france": ("EUR", 180),
    "paris": ("EUR", 220),
    "germany": ("EUR", 160),
    "berlin": ("EUR", 160),
    "italy": ("EUR", 170),
    "rome": ("EUR", 190),
    "spain": ("EUR", 150),
    "barcelona": ("EUR", 180),
    "amsterdam": ("EUR", 200),
    "greece": ("EUR", 140),
    "portugal": ("EUR", 130),
    "uk": ("GBP", 150),
    "london": ("GBP", 180),
    "switzerland": ("CHF", 250),
    "zurich": ("CHF", 280),
    "usa": ("USD", 200),
    "new york": ("USD", 300),
    "los angeles": ("USD", 250),
    "san francisco": ("USD", 270),
    "canada": ("CAD", 200),
    "toronto": ("CAD", 220),
    "australia": ("AUD", 220),
    "sydney": ("AUD", 260),
    "new zealand": ("NZD", 200),
}

TRANSPORT_DATA: list[dict[str, Any]] = [
    {
        "id": "TR-PAR-001",
        "destination": "paris",
        "type": "Flight",
        "provider": "Air France (Simulated)",
        "price": 620.0,
        "departure_time": "08:10",
        "arrival_time": "14:45",
        "duration": "6h 35m",
    },
    {
        "id": "TR-PAR-002",
        "destination": "paris",
        "type": "Train",
        "provider": "EuroRail Express (Simulated)",
        "price": 190.0,
        "departure_time": "09:00",
        "arrival_time": "18:20",
        "duration": "9h 20m",
    },
    {
        "id": "TR-PAR-003",
        "destination": "paris",
        "type": "Bus",
        "provider": "FlixBus Coach (Simulated)",
        "price": 95.0,
        "departure_time": "07:00",
        "arrival_time": "20:00",
        "duration": "13h 00m",
    },
    {
        "id": "TR-TOK-001",
        "destination": "tokyo",
        "type": "Flight",
        "provider": "Japan Airlines (Simulated)",
        "price": 990.0,
        "departure_time": "10:25",
        "arrival_time": "23:15",
        "duration": "12h 50m",
    },
    {
        "id": "TR-TOK-002",
        "destination": "tokyo",
        "type": "Train",
        "provider": "Shinkansen Connect (Simulated)",
        "price": 240.0,
        "departure_time": "06:30",
        "arrival_time": "11:00",
        "duration": "4h 30m",
    },
    {
        "id": "TR-TOK-003",
        "destination": "tokyo",
        "type": "Bus",
        "provider": "Highway Express (Simulated)",
        "price": 70.0,
        "departure_time": "22:00",
        "arrival_time": "06:00",
        "duration": "8h 00m",
    },
    {
        "id": "TR-BAL-001",
        "destination": "bali",
        "type": "Flight",
        "provider": "Garuda Indonesia (Simulated)",
        "price": 540.0,
        "departure_time": "11:40",
        "arrival_time": "16:50",
        "duration": "5h 10m",
    },
    {
        "id": "TR-BAL-002",
        "destination": "bali",
        "type": "Bus",
        "provider": "Island Hopper (Simulated)",
        "price": 45.0,
        "departure_time": "08:00",
        "arrival_time": "12:30",
        "duration": "4h 30m",
    },
    {
        "id": "TR-BAL-003",
        "destination": "bali",
        "type": "Train",
        "provider": "Java Rail (Simulated)",
        "price": 120.0,
        "departure_time": "05:45",
        "arrival_time": "10:15",
        "duration": "4h 30m",
    },
    {
        "id": "TR-ROM-001",
        "destination": "rome",
        "type": "Flight",
        "provider": "ITA Airways (Simulated)",
        "price": 560.0,
        "departure_time": "09:15",
        "arrival_time": "15:10",
        "duration": "5h 55m",
    },
    {
        "id": "TR-ROM-002",
        "destination": "rome",
        "type": "Train",
        "provider": "Frecciarossa High-Speed (Simulated)",
        "price": 145.0,
        "departure_time": "08:30",
        "arrival_time": "13:00",
        "duration": "4h 30m",
    },
    {
        "id": "TR-DUB-001",
        "destination": "dubai",
        "type": "Flight",
        "provider": "Emirates Demo Air (Simulated)",
        "price": 480.0,
        "departure_time": "14:20",
        "arrival_time": "18:55",
        "duration": "4h 35m",
    },
    {
        "id": "TR-GOA-001",
        "destination": "goa",
        "type": "Flight",
        "provider": "IndiGo Demo (Simulated)",
        "price": 95.0,
        "departure_time": "07:45",
        "arrival_time": "09:15",
        "duration": "1h 30m",
    },
    {
        "id": "TR-GOA-002",
        "destination": "goa",
        "type": "Train",
        "provider": "Konkan Rail Express (Simulated)",
        "price": 32.0,
        "departure_time": "20:10",
        "arrival_time": "07:30",
        "duration": "11h 20m",
    },
    {
        "id": "TR-GOA-003",
        "destination": "goa",
        "type": "Bus",
        "provider": "Coastal Sleeper Coach (Simulated)",
        "price": 24.0,
        "departure_time": "21:30",
        "arrival_time": "08:45",
        "duration": "11h 15m",
    },
]

HOTEL_DATA: list[dict[str, Any]] = [
    {
        "id": "HT-PAR-001",
        "destination": "paris",
        "name": "Seine View Hotel",
        "price_per_night": 180.0,
        "rating": 4.3,
        "location": "7th Arrondissement",
        "amenities": ["WiFi", "Breakfast", "River View"],
        "image_url": "https://images.unsplash.com/photo-1502602898657-3e91760cbb34?w=800",
    },
    {
        "id": "HT-PAR-002",
        "destination": "paris",
        "name": "Louvre Central Inn",
        "price_per_night": 120.0,
        "rating": 4.0,
        "location": "1st Arrondissement",
        "amenities": ["WiFi", "Metro Access"],
        "image_url": "https://images.unsplash.com/photo-1431274172761-fca41d930114?w=800",
    },
    {
        "id": "HT-PAR-003",
        "destination": "paris",
        "name": "Paris Grand Palace",
        "price_per_night": 320.0,
        "rating": 4.8,
        "location": "Champs-Elysees",
        "amenities": ["Spa", "Pool", "Concierge"],
        "image_url": "https://images.unsplash.com/photo-1455587734955-081b22074882?w=800",
    },
    {
        "id": "HT-TOK-001",
        "destination": "tokyo",
        "name": "Shibuya Sky Stay",
        "price_per_night": 210.0,
        "rating": 4.5,
        "location": "Shibuya",
        "amenities": ["WiFi", "City View", "Gym"],
        "image_url": "https://images.unsplash.com/photo-1540959733332-eab4deabeeaf?w=800",
    },
    {
        "id": "HT-TOK-002",
        "destination": "tokyo",
        "name": "Asakusa Budget Rooms",
        "price_per_night": 95.0,
        "rating": 4.1,
        "location": "Asakusa",
        "amenities": ["WiFi", "Self Check-in"],
        "image_url": "https://images.unsplash.com/photo-1554797589-7241bb691973?w=800",
    },
    {
        "id": "HT-TOK-003",
        "destination": "tokyo",
        "name": "Imperial Tokyo Suites",
        "price_per_night": 360.0,
        "rating": 4.9,
        "location": "Chiyoda",
        "amenities": ["Spa", "Pool", "Fine Dining"],
        "image_url": "https://images.unsplash.com/photo-1513553404607-988d4c84352f?w=800",
    },
    {
        "id": "HT-BAL-001",
        "destination": "bali",
        "name": "Ubud Forest Retreat",
        "price_per_night": 160.0,
        "rating": 4.6,
        "location": "Ubud",
        "amenities": ["Breakfast", "Yoga Deck", "Pool"],
        "image_url": "https://images.unsplash.com/photo-1537996194471-e657df975ab4?w=800",
    },
    {
        "id": "HT-BAL-002",
        "destination": "bali",
        "name": "Kuta Budget Lodge",
        "price_per_night": 75.0,
        "rating": 3.9,
        "location": "Kuta",
        "amenities": ["WiFi", "Airport Shuttle"],
        "image_url": "https://images.unsplash.com/photo-1522708323590-d24dbb6b0267?w=800",
    },
    {
        "id": "HT-BAL-003",
        "destination": "bali",
        "name": "Nusa Dua Luxury Bay",
        "price_per_night": 310.0,
        "rating": 4.8,
        "location": "Nusa Dua",
        "amenities": ["Private Beach", "Spa", "Infinity Pool"],
        "image_url": "https://images.unsplash.com/photo-1520250497591-112f2f40a3f4?w=800",
    },
    {
        "id": "HT-ROM-001",
        "destination": "rome",
        "name": "Trastevere Boutique Stay",
        "price_per_night": 165.0,
        "rating": 4.5,
        "location": "Trastevere",
        "amenities": ["WiFi", "Breakfast", "Terrace"],
        "image_url": "https://images.unsplash.com/photo-1552832230-c0197dd311b5?w=800",
    },
    {
        "id": "HT-ROM-002",
        "destination": "rome",
        "name": "Termini Smart Inn",
        "price_per_night": 105.0,
        "rating": 4.1,
        "location": "Termini Central",
        "amenities": ["WiFi", "24h Desk"],
        "image_url": "https://images.unsplash.com/photo-1555993539-1732b0258235?w=800",
    },
    {
        "id": "HT-DUB-001",
        "destination": "dubai",
        "name": "Downtown Marina Suites",
        "price_per_night": 230.0,
        "rating": 4.7,
        "location": "Downtown Dubai",
        "amenities": ["Pool", "Gym", "Metro Link"],
        "image_url": "https://images.unsplash.com/photo-1512453979798-5ea266f8880c?w=800",
    },
    {
        "id": "HT-GOA-001",
        "destination": "goa",
        "name": "Baga Palms Resort",
        "price_per_night": 95.0,
        "rating": 4.4,
        "location": "North Goa",
        "amenities": ["Pool", "Beach Access", "Breakfast"],
        "image_url": "https://images.unsplash.com/photo-1520250497591-112f2f40a3f4?w=800",
    },
    {
        "id": "HT-GOA-002",
        "destination": "goa",
        "name": "Palolem Breeze Cottage",
        "price_per_night": 65.0,
        "rating": 4.2,
        "location": "South Goa",
        "amenities": ["WiFi", "Garden View"],
        "image_url": "https://images.unsplash.com/photo-1522708323590-d24dbb6b0267?w=800",
    },
]

FALLBACK_HOTEL_IMAGE = "https://images.unsplash.com/photo-1455587734955-081b22074882?w=800"
FALLBACK_DESTINATION_IMAGE = "https://images.unsplash.com/photo-1469474968028-56623f02e42e?w=1200"

DESTINATION_IMAGES: dict[str, str] = {
    "paris": "https://images.unsplash.com/photo-1502602898657-3e91760cbb34?w=1200",
    "tokyo": "https://images.unsplash.com/photo-1540959733332-eab4deabeeaf?w=1200",
    "bali": "https://images.unsplash.com/photo-1537996194471-e657df975ab4?w=1200",
    "london": "https://images.unsplash.com/photo-1513635269975-59663e0ac1ad?w=1200",
    "new york": "https://images.unsplash.com/photo-1485871981521-5b1fd3805eee?w=1200",
    "rome": "https://images.unsplash.com/photo-1552832230-c0197dd311b5?w=1200",
    "barcelona": "https://images.unsplash.com/photo-1539037116277-4db20889f2d4?w=1200",
    "dubai": "https://images.unsplash.com/photo-1512453979798-5ea266f8880c?w=1200",
    "singapore": "https://images.unsplash.com/photo-1525625293386-3f8f99389edd?w=1200",
    "sydney": "https://images.unsplash.com/photo-1506973035872-a4ec16b8e8d9?w=1200",
    "bangkok": "https://images.unsplash.com/photo-1508009603885-50cf7c8dd0d5?w=1200",
    "amsterdam": "https://images.unsplash.com/photo-1534351590666-13e3e96b5017?w=1200",
    "istanbul": "https://images.unsplash.com/photo-1524231757912-21f4fe3a7200?w=1200",
    "goa": "https://images.unsplash.com/photo-1512343879784-a960bf40e7f2?w=1200",
    "switzerland": "https://images.unsplash.com/photo-1530122037265-a5f1f91d3b99?w=1200",
    "new zealand": "https://images.unsplash.com/photo-1507699622108-4be3abd695ad?w=1200",
}

DEFAULT_PLACES_BY_DESTINATION: dict[str, list[str]] = {
    "paris": ["Eiffel Tower", "Louvre Museum", "Montmartre", "Notre-Dame Cathedral"],
    "tokyo": ["Shibuya Crossing", "Senso-ji Temple", "Tokyo Skytree", "Shinjuku"],
    "bali": ["Uluwatu Temple", "Tegallalang Rice Terrace", "Nusa Penida", "Ubud Market"],
    "rome": ["Colosseum", "Trevi Fountain", "Vatican Museums", "Pantheon"],
    "barcelona": ["Sagrada Familia", "Park Guell", "Las Ramblas", "Gothic Quarter"],
    "dubai": ["Burj Khalifa", "Dubai Mall", "Palm Jumeirah", "Al Fahidi District"],
    "singapore": ["Marina Bay Sands", "Gardens by the Bay", "Sentosa Island", "Chinatown"],
    "sydney": ["Sydney Opera House", "Bondi Beach", "Sydney Harbour Bridge", "The Rocks"],
    "bangkok": ["Grand Palace", "Wat Arun", "Chatuchak Market", "Chao Phraya River"],
    "amsterdam": ["Anne Frank House", "Rijksmuseum", "Amsterdam Canals", "Jordaan"],
    "istanbul": ["Hagia Sophia", "Blue Mosque", "Grand Bazaar", "Bosphorus Cruise"],
    "goa": ["Baga Beach", "Fort Aguada", "Old Goa Churches", "Palolem Beach"],
}

DESTINATION_FINDER_CATALOG: dict[str, dict[str, Any]] = {
    "Beach": {
        "destination": "Bali",
        "country": "Indonesia",
        "trip_score": 92,
        "budget_fit": 9,
        "weather_fit": 10,
        "activity_fit": 9,
        "comfort_fit": 8,
        "daily_cost_usd": 140,
        "highlights": ["Surf beaches & cliffside sunsets", "Ubud rice terraces", "Relaxed beach resorts"],
    },
    "Adventure": {
        "destination": "New Zealand",
        "country": "New Zealand",
        "trip_score": 90,
        "budget_fit": 8,
        "weather_fit": 9,
        "activity_fit": 10,
        "comfort_fit": 9,
        "daily_cost_usd": 210,
        "highlights": ["Queenstown alpine trails", "Fjord cruises", "Outdoor adventure sports"],
    },
    "Nature": {
        "destination": "Switzerland",
        "country": "Switzerland",
        "trip_score": 89,
        "budget_fit": 7,
        "weather_fit": 10,
        "activity_fit": 9,
        "comfort_fit": 10,
        "daily_cost_usd": 240,
        "highlights": ["Scenic rail routes", "Alpine lakes & peaks", "Clean mountain towns"],
    },
    "Culture": {
        "destination": "Rome",
        "country": "Italy",
        "trip_score": 91,
        "budget_fit": 8,
        "weather_fit": 9,
        "activity_fit": 10,
        "comfort_fit": 9,
        "daily_cost_usd": 175,
        "highlights": ["Ancient Colosseum & Forum", "Vatican Museums", "Historic neighborhoods"],
    },
    "Food": {
        "destination": "Tokyo",
        "country": "Japan",
        "trip_score": 93,
        "budget_fit": 8,
        "weather_fit": 9,
        "activity_fit": 10,
        "comfort_fit": 9,
        "daily_cost_usd": 185,
        "highlights": ["Tsukiji outer market", "Ramen & izakaya alleys", "Efficient metro network"],
    },
    "Shopping": {
        "destination": "Dubai",
        "country": "UAE",
        "trip_score": 88,
        "budget_fit": 8,
        "weather_fit": 8,
        "activity_fit": 9,
        "comfort_fit": 10,
        "daily_cost_usd": 200,
        "highlights": ["Dubai Mall & Gold Souk", "Burj Khalifa observation deck", "Desert evening safaris"],
    },
    "Relaxation": {
        "destination": "Goa",
        "country": "India",
        "trip_score": 90,
        "budget_fit": 10,
        "weather_fit": 9,
        "activity_fit": 8,
        "comfort_fit": 9,
        "daily_cost_usd": 95,
        "highlights": ["Calm South Goa beaches", "Portuguese heritage quarters", "Coastal seafood shacks"],
    },
}


def normalize_destination(destination: str) -> str:
    return destination.strip().lower()


def get_currency_for_destination(destination: str) -> tuple[str, int]:
    key = normalize_destination(destination)
    if key in DESTINATION_CURRENCY_MAP:
        return DESTINATION_CURRENCY_MAP[key]
    for dest_key, value in DESTINATION_CURRENCY_MAP.items():
        if dest_key in key or key in dest_key:
            return value
    return ("USD", 170)


def get_destination_image(destination: str) -> str:
    return DESTINATION_IMAGES.get(normalize_destination(destination), FALLBACK_DESTINATION_IMAGE)


def get_default_places(destination: str) -> list[str]:
    normalized = normalize_destination(destination)
    return deepcopy(
        DEFAULT_PLACES_BY_DESTINATION.get(
            normalized,
            ["City Center", "Historic Quarter", "Local Market", "Cultural Museum"],
        )
    )


def _city_code(name: str) -> str:
    letters = "".join(ch for ch in name.upper() if ch.isalpha())
    if len(letters) >= 3:
        return letters[:3]
    digest = hashlib.md5(name.encode("utf-8")).hexdigest()[:3].upper()
    return (letters + digest)[:3]


def _deterministic_hotels_for_destination(destination: str) -> list[dict[str, Any]]:
    normalized = normalize_destination(destination)
    static = [deepcopy(h) for h in HOTEL_DATA if h["destination"] == normalized]
    if static:
        return static

    code = _city_code(destination)
    title = destination.strip().title() or "Destination"
    img = get_destination_image(destination)
    seed = int(hashlib.md5(normalized.encode("utf-8")).hexdigest()[:4], 16)
    base = 85 + (seed % 45)
    return [
        {
            "id": f"HT-{code}-001",
            "destination": normalized,
            "name": f"{title} Central Boutique Hotel",
            "price_per_night": float(base + 55),
            "rating": 4.5,
            "location": f"Central {title}",
            "amenities": ["WiFi", "Breakfast", "24h Reception"],
            "image_url": img,
        },
        {
            "id": f"HT-{code}-002",
            "destination": normalized,
            "name": f"{title} Budget Stay Inn",
            "price_per_night": float(base),
            "rating": 4.0,
            "location": f"{title} Transit District",
            "amenities": ["WiFi", "Self Check-in"],
            "image_url": FALLBACK_HOTEL_IMAGE,
        },
        {
            "id": f"HT-{code}-003",
            "destination": normalized,
            "name": f"Grand {title} Palace Suites",
            "price_per_night": float(base + 185),
            "rating": 4.8,
            "location": f"{title} Heritage Quarter",
            "amenities": ["Spa", "Pool", "Concierge", "Airport Transfer"],
            "image_url": img,
        },
    ]


def _deterministic_transport_for_route(
    departure_city: str,
    destination: str,
) -> list[dict[str, Any]]:
    normalized = normalize_destination(destination)
    static = [deepcopy(t) for t in TRANSPORT_DATA if t["destination"] == normalized]
    if static:
        return static

    code = _city_code(destination)
    seed = int(hashlib.md5(f"{departure_city}:{normalized}".encode("utf-8")).hexdigest()[:4], 16)
    flight_price = float(280 + (seed % 260))
    train_price = float(85 + (seed % 90))
    bus_price = float(40 + (seed % 45))
    return [
        {
            "id": f"TR-{code}-001",
            "destination": normalized,
            "type": "Flight",
            "provider": f"{destination.strip().title()} Air Express (Simulated)",
            "price": flight_price,
            "departure_time": "08:30",
            "arrival_time": "13:15",
            "duration": "4h 45m",
        },
        {
            "id": f"TR-{code}-002",
            "destination": normalized,
            "type": "Train",
            "provider": "InterCity Rail Link (Simulated)",
            "price": train_price,
            "departure_time": "09:15",
            "arrival_time": "16:30",
            "duration": "7h 15m",
        },
        {
            "id": f"TR-{code}-003",
            "destination": normalized,
            "type": "Bus",
            "provider": "Metroline Coach (Simulated)",
            "price": bus_price,
            "departure_time": "07:00",
            "arrival_time": "18:00",
            "duration": "11h 00m",
        },
    ]


def get_local_transport_for_destination(destination: str) -> list[dict[str, Any]]:
    title = destination.strip().title() or "City"
    code = _city_code(destination)
    return [
        {
            "id": f"LT-{code}-001",
            "type": "Metro",
            "name": f"{title} Metro / Rapid Transit",
            "price_range": "$1.50 - $4.00 per ride (Estimated)",
            "description": f"Fastest way to reach major neighborhoods and attractions in {title}.",
            "recommended": True,
        },
        {
            "id": f"LT-{code}-002",
            "type": "Bus",
            "name": f"{title} City Loop Bus",
            "price_range": "$1.00 - $3.00 per ride (Estimated)",
            "description": "Broad coverage across residential areas and viewpoints.",
            "recommended": False,
        },
        {
            "id": f"LT-{code}-003",
            "type": "Taxi",
            "name": "Licensed City Cab / Ride-Share",
            "price_range": "$8.00 - $25.00 per trip (Estimated)",
            "description": "Convenient door-to-door option for airport transfers and late evenings.",
            "recommended": False,
        },
    ]


def build_hotel_options(destination: str, max_price: float | None = None) -> list[dict[str, Any]]:
    hotels = _deterministic_hotels_for_destination(destination)
    if max_price is not None and max_price > 0:
        filtered = [h for h in hotels if h["price_per_night"] <= max_price]
        if filtered:
            return filtered
    return hotels


def build_transport_options(
    departure_city: str,
    destination: str,
    travellers: int = 1,
) -> list[dict[str, Any]]:
    safe_travellers = max(1, travellers)
    options = _deterministic_transport_for_route(departure_city, destination)
    enriched: list[dict[str, Any]] = []
    for item in options:
        price = float(item["price"])
        enriched.append(
            {
                "id": item["id"],
                "departure_city": departure_city.strip().title() or "Origin",
                "destination": destination.strip().title(),
                "type": item["type"],
                "provider": item["provider"],
                "price_per_traveler": round(price, 2),
                "total_price": round(price * safe_travellers, 2),
                "departure_time": item["departure_time"],
                "arrival_time": item["arrival_time"],
                "duration": item["duration"],
                "is_simulated": True,
            }
        )
    return enriched
