import random
#  FLIGHT BOOK
def book_flight(source, destination):

    base_price = 4500

    metro_routes = ["delhi", "mumbai", "bangalore", "hyderabad", "chennai"]

    if source.lower() in metro_routes or destination.lower() in metro_routes:
        price = base_price + random.randint(2500, 6000)
    else:
        price = base_price + random.randint(1500, 3500)

    return {
        "type": "flight",
        "price": price,
        "ticket_id": f"FL{random.randint(1000,9999)}",
        "status": "confirmed"
    }
#  BUS BOOKING

def book_bus(source, destination):

    price = random.randint(900, 2800)

    return {
        "type": "bus",
        "price": price,
        "ticket_id": f"BS{random.randint(1000,9999)}",
        "status": "confirmed"
    }
#  HOTEL SEARCH

def search_hotels(destination):

    return [
        {"name": "Budget Stay", "price_per_night": 1800, "rating": 3.8},
        {"name": "Comfort Rooms", "price_per_night": 2800, "rating": 4.2},
        {"name": "Grand Palace", "price_per_night": 4500, "rating": 4.5},
        {"name": "Luxury Inn", "price_per_night": 6500, "rating": 4.8},
    ]
#  HOTEL BOOKING

def book_hotel(hotel, days):

    total_price = hotel["price_per_night"] * days

    return {
        "hotel_name": hotel["name"],
        "price": total_price,
        "rating": hotel["rating"],
        "booking_id": f"HT{random.randint(1000,9999)}",
        "status": "confirmed"
    }