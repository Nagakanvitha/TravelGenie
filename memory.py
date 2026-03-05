
#  MEMORY STORAGE
trip_history = []

#  SAVE TRIP
def save_trip(trip):

    trip_history.append({
        "plan": trip.get("plan"),
        "transport": trip.get("transport"),
        "hotel": trip.get("hotel"),
        "total_cost": trip.get("total_cost"),
        "status": trip.get("status")
    })
#  GET HISTORY
def get_history():

    return trip_history