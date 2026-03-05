import os
import math
from openai import OpenAI
from dotenv import load_dotenv
from tools import book_flight, book_bus, search_hotels, book_hotel

load_dotenv()

api_key = os.getenv("OPENAI_API_KEY")

if not api_key:
    raise ValueError("API KEY NOT FOUND! Check your .env file")

client = OpenAI(
    api_key=api_key,
    base_url="https://openrouter.ai/api/v1"
)

#  PLANNER AGENT
def planner_agent(source, destination, days, people):

    prompt = f"""
    Create a short smart travel plan for {people} people
    for a {days}-day trip from {source} to {destination}.
    Include:
    - Suggested travel mode
    - Experience overview
    """

    res = client.chat.completions.create(
        model="openai/gpt-4o-mini",
        messages=[{"role": "user", "content": prompt}]
    )

    return res.choices[0].message.content.strip()
#  HOTEL SELECTION

def select_hotel(destination, days, remaining_budget):

    hotels = search_hotels(destination)

    affordable = [
        h for h in hotels
        if h["price_per_night"] * days <= remaining_budget
    ]

    if affordable:
        return max(affordable, key=lambda x: x["rating"])

    return min(hotels, key=lambda x: x["price_per_night"])



#  TRANSPORT DECISION

def choose_transport(source, destination, attempt):

    short_distance_places = ["tirupati", "vizag", "warangal", "vijayawada"]

    if destination.lower() in short_distance_places:
        return "bus"

    if attempt == 0:
        return "flight"
    return "bus"


# EXECUTION AGENT
def execution_agent(source, destination, days, budget, people, attempt, start_date, end_date):

    import random

    # 🔍 Simulate availability (10% chance unavailable)
    availability_check = random.random()

    if availability_check < 0.1:
        return {
            "status": "unavailable",
            "reason": "Bookings not available for selected dates"
        }

    transport_type = choose_transport(source, destination, attempt)

    if transport_type == "flight":
        transport = book_flight(source, destination)

        # Realistic redirect
        transport["booking_link"] = f"https://www.google.com/travel/flights?q=flights+from+{source}+to+{destination}+on+{start_date}"

    else:
        transport = book_bus(source, destination)

        transport["booking_link"] = f"https://www.google.com/search?q=buses+from+{source}+to+{destination}+on+{start_date}"

    # Add travel dates
    transport["travel_date"] = str(start_date)
    transport["return_date"] = str(end_date)

    # Stay logic
    hotel_days = days if attempt < 2 else max(1, days - 1)

    # Scale transport
    transport["price"] *= people

    remaining_budget = budget - transport["price"]

    hotels = search_hotels(destination)

    if attempt < 2:
        hotel_choice = select_hotel(destination, hotel_days, remaining_budget)
    else:
        hotel_choice = min(hotels, key=lambda x: x["price_per_night"])

    hotel = book_hotel(hotel_choice, hotel_days)

    # Realistic hotel redirect
    hotel["booking_link"] = f"https://www.google.com/travel/hotels/{destination}?checkin={start_date}&checkout={end_date}"

    # Room sharing
    rooms_needed = math.ceil(people / 2)
    hotel["price"] *= rooms_needed

    return {
        "status": "available",
        "transport": transport,
        "hotel": hotel,
        "hotel_days": hotel_days
    }



#  CRITIC AGENT

def critic_agent(result, budget):

    total_cost = result["transport"]["price"] + result["hotel"]["price"]

    if total_cost > budget:
        return "Budget exceeded"

    return "OK"

#  MASTER AGENT
def master_agent(source, destination, days, budget, people, start_date, end_date):

    try:
        original_plan = planner_agent(source, destination, days, people)
    except Exception as e:
        return {"status": "error", "message": str(e)}

    for attempt in range(3):

        result = execution_agent(source, destination, days, budget, people, attempt, start_date, end_date)

        # 🚨 If unavailable → stop immediately
        if result.get("status") == "unavailable":
            return {
                "status": "unavailable",
                "message": "❌ Bookings not available for selected dates"
            }

        feedback = critic_agent(result, budget)

        if feedback == "OK":

            booked_days = result.get("hotel_days", days)

            try:
                adjusted_plan = planner_agent(source, destination, booked_days, people)
            except:
                adjusted_plan = original_plan

            result["plan"] = adjusted_plan
            result["total_cost"] = (
                result["transport"]["price"] +
                result["hotel"]["price"]
            )
            result["status"] = "confirmed"

            return result

    return {
        "status": "failed",
        "message": "❌ Could not generate trip within budget"
    }