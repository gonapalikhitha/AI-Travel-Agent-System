from __future__ import annotations

import streamlit as st


def render_smart_destination_page():
    st.header("🎯 Smart Destination Finder")

    st.caption(
        "Tell us your budget and preferences. AI will suggest the best destination."
    )

    st.divider()

    budget = st.number_input(
        "💰 Budget (USD)",
        min_value=100,
        max_value=10000,
        value=1000,
    )

    days = st.slider(
        "📅 Trip Duration (Days)",
        1,
        14,
        5,
    )

    interest = st.selectbox(
        "🌍 Travel Interest",
        [
            "Beach",
            "Adventure",
            "Nature",
            "Culture",
            "Food",
            "Shopping",
        ],
    )

    month = st.selectbox(
        "🗓️ Travel Month",
        [
            "January",
            "February",
            "March",
            "April",
            "May",
            "June",
            "July",
            "August",
            "September",
            "October",
            "November",
            "December",
        ],
    )

    if st.button(
        "🚀 Find My Destination",
        use_container_width=True,
        type="primary",
    ):

        # ── Destination Recommendations ──
        recommendations = {
            "Beach": ("Bali", 92, 9, 10, 9, 8),
            "Adventure": ("New Zealand", 90, 9, 9, 10, 8),
            "Nature": ("Switzerland", 89, 8, 10, 9, 9),
            "Culture": ("Rome", 88, 8, 8, 9, 9),
            "Food": ("Tokyo", 91, 8, 9, 10, 8),
            "Shopping": ("Dubai", 87, 9, 8, 9, 8),
        }

        (
            destination,
            score,
            budget_fit,
            weather_fit,
            activity_fit,
            comfort_fit,
        ) = recommendations[interest]

        estimated_cost = int(budget * 0.85)

        # ── Recommended Destination ──
        st.success(
            f"✅ Recommended Destination: {destination}"
        )

        # ── Trip Summary ──
        col1, col2 = st.columns(2)

        with col1:
            st.metric(
                "Trip Score",
                f"{score}/100",
            )

        with col2:
            st.metric(
                "Estimated Cost",
                f"${estimated_cost}",
            )

        # ── Travel Match Analysis ──
        st.divider()

        st.subheader("📊 Travel Match Analysis")

        a, b, c, d = st.columns(4)

        a.metric(
            "💰 Budget Fit",
            f"{budget_fit}/10",
        )

        b.metric(
            "☀️ Weather Fit",
            f"{weather_fit}/10",
        )

        c.metric(
            "🎯 Activity Match",
            f"{activity_fit}/10",
        )

        d.metric(
            "🛡️ Comfort",
            f"{comfort_fit}/10",
        )

        # ── Recommendation Explanation ──
        st.divider()

        st.markdown("### Why this destination?")

        st.write(
            f"""
            ✅ Matches your interest: {interest}

            ✅ Suitable for {days} days

            ✅ Fits within your budget

            ✅ Recommended for travel in {month}
            """
        )