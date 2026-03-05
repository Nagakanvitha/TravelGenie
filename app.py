import streamlit as st
from agents import master_agent
from memory import save_trip, get_history
from datetime import date

st.set_page_config(page_title="TRAVELGENIE AI", layout="centered")

st.title("🌍 TRAVELGENIE - Autonomous Travel Booking Agent 🤖")

menu = st.sidebar.selectbox("Menu", ["Plan Trip", "History"])


# PLAN TRIP

if menu == "Plan Trip":

    st.header(" Plan Your Smart Trip")

    source = st.text_input(" Source")
    destination = st.text_input(" Destination")

    # DATE INPUT
    start_date = st.date_input("📅 Travel Start Date")
    end_date = st.date_input("📅 Travel End Date")

    budget = st.number_input("💰 Budget (₹)", min_value=1000, step=1000)
    people = st.number_input("👥 Number of People", min_value=1, step=1)

    if st.button("🚀 Book My Trip"):

        # -------- BASIC VALIDATION --------
        if not source.strip():
            st.error("Please enter Source")
            st.stop()

        if not destination.strip():
            st.error("Please enter Destination")
            st.stop()

        if source.lower() == destination.lower():
            st.error("Source and Destination cannot be the same")
            st.stop()

        # -------- DATE VALIDATION --------
        today = date.today()

        if start_date < today:
            st.error(" Please enter valid date")
            st.stop()

        if end_date <= start_date:
            st.error(" Please enter valid date")
            st.stop()

        # -------- CALCULATE DAYS --------
        days = (end_date - start_date).days

        # -------- RUN AGENT --------
        with st.spinner(" AI Agent is Planning & Booking..."):
            result = master_agent(source, destination, days, budget, people, start_date, end_date)
            if result["status"] == "unavailable":
                st.error(result["message"])
                st.stop()

        # -------- SUCCESS --------
        if result["status"] == "confirmed":

            st.success(" Trip Booked Successfully!")

            st.subheader(" AI Generated Travel Plan")
            st.write(result["plan"])

            st.markdown("---")

            # Transport Details
            st.subheader(" Transport Details")
            transport = result["transport"]
            st.write(f"Type: {transport['type']}")
            st.write(f"Price: ₹{transport['price']}")
            st.write(f"Ticket ID: {transport['ticket_id']}")
            st.markdown(f"[ Book Transport Here]({transport['booking_link']})")
            st.write(f"Travel Date: {transport['travel_date']}")
            st.write(f"Return Date: {transport['return_date']}")

            st.markdown("---")

            # Hotel Details
            st.subheader(" Hotel Booking")
            hotel = result["hotel"]
            st.write(f"Hotel: {hotel['hotel_name']}")
            st.write(f"Rating: ⭐ {hotel['rating']}")
            st.write(f"Price: ₹{hotel['price']}")
            st.write(f"Booking ID: {hotel['booking_id']}")
            st.markdown(f"[ Book Hotel Here]({hotel['booking_link']})")

            st.markdown("---")

            # Total Cost
            st.subheader("💰 Total Cost")
            st.success(f"₹ {result['total_cost']}")

            st.markdown("---")

            save_trip(result)

        else:
            st.error("❌ Could not generate trip within budget")


# -------------------------
# HISTORY
# -------------------------
if menu == "History":

    st.header(" Trip History")

    history = get_history()

    if not history:
        st.info("No trips booked yet")
    else:
        for i, trip in enumerate(history):

            st.markdown(f"### Trip {i+1}")

            st.write("🧠 Plan:")
            st.write(trip.get("plan", ""))

            st.write("✈️ Transport:")
            st.write(trip.get("transport", {}))

            st.write("🏨 Hotel:")
            st.write(trip.get("hotel", {}))

            st.write("💰 Total Cost:")
            st.write(trip.get("total_cost", ""))

            st.markdown("---")