from fast_flights import FlightQuery, Passengers, create_query, get_flights

try:
    query = create_query(
        flights=[FlightQuery(date="2026-07-01", from_airport="BOM", to_airport="DEL")],
        trip="one-way",
        seat="economy",
        passengers=Passengers(adults=2, children=1, infants_in_seat=0, infants_on_lap=0),
    )
    result = get_flights(query)
    print("Flights result:", getattr(result, "flights", result))
except Exception as e:
    print("Flight lookup error:", e)

