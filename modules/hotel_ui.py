from __future__ import annotations

import pandas as pd
import streamlit as st

from services.mock_backend import fetch_hotel_options


def _star_rating(rating: float) -> str:
    full = int(rating)
    half = 1 if rating - full >= 0.5 else 0
    empty = 5 - full - half

    return (
        "⭐" * full
        + ("✨" if half else "")
        + ("☆" * empty)
        + f" ({rating})"
    )


def render_hotel_page() -> None:
    st.header("🏨 Hotel Recommendations")
    st.caption(
        "Browse, compare, and select the perfect hotel for your stay."
    )

    trip_input = st.session_state.trip_input

    if not trip_input:
        st.info("📝 Please complete **Trip Creation** first.")
        return

    # ── Fetch Hotel Options ──
    if st.button(
        "🔍 Fetch Hotel Options",
        type="primary",
        use_container_width=True,
    ):
        st.session_state.hotel_options = fetch_hotel_options(trip_input)
        st.session_state.selected_hotel = None
        st.rerun()

    options = st.session_state.hotel_options

    if not options:
        st.info("👆 Click above to fetch hotel recommendations.")
        return

    # ── Hotel Cards ──
    st.markdown("### 🏩 Available Hotels")

    for item in options:
        with st.container(border=True):
            st.subheader(f"🏨 {item['name']}")

            st.caption(f"📍 {item['location']}")

            st.write(_star_rating(item["rating"]))

            amenities = item.get("amenities", [])

            if amenities:
                st.write(
                    " • ".join([f"✅ {a}" for a in amenities])
                )

            col1, col2 = st.columns([3, 1])

            with col1:
                st.markdown(
                    f"### 💰 ${int(item['price_per_night'])}/night"
                )

            with col2:
                st.button(
                    "Select",
                    key=f"hotel_{item['id']}",
                    use_container_width=True,
                    on_click=lambda hotel=item: st.session_state.update(
                        selected_hotel=hotel
                    ),
                )

            st.markdown("")

    # ── Data Table ──
    df = pd.DataFrame(options)[
        [
            "name",
            "price_per_night",
            "rating",
            "location",
            "amenities",
        ]
    ]

    df = df.rename(
        columns={
            "name": "🏨 Hotel",
            "price_per_night": "💲 Price/Night",
            "rating": "⭐ Rating",
            "location": "📍 Location",
            "amenities": "🏷️ Amenities",
        }
    )

    with st.expander("📊 Compare in Table View"):
        st.dataframe(
            df,
            use_container_width=True,
            hide_index=True,
        )

    # ── Hotel Selection ──
    st.divider()

    selected_hotel = st.session_state.selected_hotel

    if selected_hotel:
        st.success("✅ Hotel confirmed!")

        st.divider()
        st.subheader("📌 Selected Hotel")

        c1, c2, c3 = st.columns(3)

        c1.metric(
            "Hotel",
            selected_hotel["name"],
        )

        c2.metric(
            "Price/Night",
            f"${int(selected_hotel['price_per_night'])}",
        )

        c3.metric(
            "Rating",
            _star_rating(selected_hotel["rating"]),
        )

        st.info(
            f"📍 {selected_hotel.get('location', '')} | "
            f"🏷️ {', '.join(selected_hotel.get('amenities', []))}"
        )
    else:
        st.info("👆 Click Select on a hotel to confirm your choice.")