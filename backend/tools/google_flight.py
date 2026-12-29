from datetime import datetime, timedelta
from typing import Any, Dict, List, Literal, Tuple

from agno.tools import tool
from fast_flights import FlightQuery, Passengers, create_query, get_flights
from loguru import logger

from config.logger import logger_hook

AIRPORT_CODES = {
    # India
    "delhi": "DEL", "new delhi": "DEL", "mumbai": "BOM", "bombay": "BOM",
    "bangalore": "BLR", "bengaluru": "BLR", "goa": "GOI", "north goa": "GOX",
    "dabolim": "GOI", "mopa": "GOX", "panaji": "GOI", "panjim": "GOI",
    "hyderabad": "HYD", "chennai": "MAA", "madras": "MAA", "kolkata": "CCU",
    "calcutta": "CCU", "ahmedabad": "AMD", "pune": "PNQ", "jaipur": "JAI",
    "kochi": "COK", "cochin": "COK", "varanasi": "VNS", "amritsar": "ATQ",
    "chandigarh": "IXC", "srinagar": "SXR", "guwahati": "GAU", "lucknow": "LKO",
    "patna": "PAT", "bhubaneswar": "BBI", "indore": "IDR", "udaipur": "UDR",
    "leh": "IXL", "dehradun": "DED", "nagpur": "NAG", "coimbatore": "CJB",
    "thiruvananthapuram": "TRV", "trivandrum": "TRV", "madurai": "IXM",
    "mangalore": "IXE", "bagdogra": "IXB", "darjeeling": "IXB", "visakhapatnam": "VTZ",
    # Asia & Middle East
    "tokyo": "HND", "osaka": "KIX", "kyoto": "KIX", "japan": "HND",
    "dubai": "DXB", "abu dhabi": "AUH", "doha": "DOH", "singapore": "SIN",
    "bangkok": "BKK", "phuket": "HKT", "bali": "DPS", "kuala lumpur": "KUL",
    "hong kong": "HKG", "seoul": "ICN", "taipei": "TPE", "colombo": "CMB",
    "kathmandu": "KTM", "maldives": "MLE", "male": "MLE", "hanoi": "HAN",
    "ho chi minh": "SGN", "manila": "MNL",
    # Europe
    "london": "LHR", "paris": "CDG", "rome": "FCO", "milan": "MXP",
    "amsterdam": "AMS", "berlin": "BER", "munich": "MUC", "frankfurt": "FRA",
    "madrid": "MAD", "barcelona": "BCN", "zurich": "ZRH", "vienna": "VIE",
    "istanbul": "IST", "athens": "ATH", "prague": "PRG", "lisbon": "LIS",
    # Americas
    "new york": "JFK", "nyc": "JFK", "los angeles": "LAX", "san francisco": "SFO",
    "chicago": "ORD", "miami": "MIA", "toronto": "YYZ", "vancouver": "YVR",
    # Oceania
    "sydney": "SYD", "melbourne": "MEL", "auckland": "AKL",
}


def resolve_airport_code(location: str, default: str = "DEL") -> str:
    if not location:
        return default
    cleaned = location.strip().lower()
    # Check known city/country map first (e.g. "goa" is 3 letters, NOT IATA code "GOA")
    if cleaned in AIRPORT_CODES:
        return AIRPORT_CODES[cleaned]
    for name, code in AIRPORT_CODES.items():
        if name in cleaned or cleaned in name:
            return code
    if len(cleaned) == 3 and cleaned.isalpha():
        return cleaned.upper()
    return default


def normalize_date_for_flights(date_str: str) -> str:
    today = datetime.now()
    if date_str:
        clean = date_str.split("T")[0].strip()
        try:
            dt = datetime.strptime(clean, "%Y-%m-%d")
            diff = (dt - today).days
            if 1 <= diff <= 300:
                return dt.strftime("%Y-%m-%d")
        except Exception:
            pass
    return (today + timedelta(days=30)).strftime("%Y-%m-%d")


def _fmt_simple_dt(dt_obj: Any) -> str:
    if dt_obj is None:
        return ""
    d = getattr(dt_obj, "date", None)
    t = getattr(dt_obj, "time", None)
    time_str = ""
    if isinstance(t, (tuple, list)) and len(t) >= 2:
        time_str = f"{int(t[0]):02d}:{int(t[1]):02d}"
    elif t is not None:
        time_str = str(t)
    date_str = ""
    if isinstance(d, (tuple, list)) and len(d) >= 3:
        date_str = f"{int(d[0]):04d}-{int(d[1]):02d}-{int(d[2]):02d}"
    elif d is not None:
        date_str = str(d)
    if date_str and time_str:
        return f"{time_str} ({date_str})"
    return time_str or date_str


def _calc_elapsed_duration(sub_flights: List[Any]) -> str:
    if not sub_flights:
        return ""
    try:
        first_dt = sub_flights[0].departure
        last_dt = sub_flights[-1].arrival
        start = datetime(
            int(first_dt.date[0]), int(first_dt.date[1]), int(first_dt.date[2]),
            int(first_dt.time[0]), int(first_dt.time[1]),
        )
        end = datetime(
            int(last_dt.date[0]), int(last_dt.date[1]), int(last_dt.date[2]),
            int(last_dt.time[0]), int(last_dt.time[1]),
        )
        mins = int((end - start).total_seconds() // 60)
        if mins > 0:
            return f"{mins // 60}h {mins % 60}m"
    except Exception:
        pass
    total_dur = sum(getattr(f, "duration", 0) or 0 for f in sub_flights)
    return f"{total_dur // 60}h {total_dur % 60}m" if total_dur > 0 else ""


def fetch_live_google_flights(
    departure: str,
    destination: str,
    date: str,
    trip: Literal["one-way", "round-trip"] = "one-way",
    adults: int = 1,
    children: int = 0,
    cabin_class: Literal["first", "business", "premium-economy", "economy"] = "economy",
    limit: int = 5,
) -> Tuple[List[Dict[str, Any]], str]:
    """Direct callable helper returning (verified_flights, google_flights_url). Never fabricates flights."""
    dep_code = resolve_airport_code(departure, default="DEL")
    dest_code = resolve_airport_code(destination, default="BOM")
    query_date = normalize_date_for_flights(date)
    adults_n = max(1, int(adults or 1))
    children_n = max(0, int(children or 0))
    total_pax = adults_n + children_n
    booking_url = (
        f"https://www.google.com/travel/flights?q=flights%20from%20{dep_code}%20to%20{dest_code}%20on%20{query_date}"
    )

    if dep_code == dest_code:
        logger.warning(f"Same origin/destination airport code ({dep_code}); skipping flight query.")
        return [], booking_url

    logger.info(
        f"Querying Google Flights: {departure} ({dep_code}) -> {destination} ({dest_code}) on {query_date} ({adults_n} adults, {children_n} children)"
    )

    try:
        query = create_query(
            flights=[FlightQuery(date=query_date, from_airport=dep_code, to_airport=dest_code)],
            trip=trip,
            seat=cabin_class,
            passengers=Passengers(adults=adults_n, children=children_n, infants_in_seat=0, infants_on_lap=0),
        )
        result = get_flights(query)
        flights_list = result if isinstance(result, list) else getattr(result, "flights", [])

        formatted_flights: List[Dict[str, Any]] = []
        for item in flights_list[:limit]:
            try:
                airline_names = getattr(item, "airlines", None) or []
                airline = ", ".join(str(a) for a in airline_names) if airline_names else "Unknown Airline"
                airline_code = str(getattr(item, "type", "") or "").strip()
                price_val = getattr(item, "price", None)
                sub_flights = getattr(item, "flights", None) or []

                dept_time = ""
                arr_time = ""
                route_codes: List[str] = []
                aircraft = ""
                if sub_flights:
                    first_f = sub_flights[0]
                    last_f = sub_flights[-1]
                    dept_time = _fmt_simple_dt(getattr(first_f, "departure", None))
                    arr_time = _fmt_simple_dt(getattr(last_f, "arrival", None))
                    for idx, leg in enumerate(sub_flights):
                        fc = getattr(getattr(leg, "from_airport", None), "code", "")
                        tc = getattr(getattr(leg, "to_airport", None), "code", "")
                        if idx == 0 and fc:
                            route_codes.append(fc)
                        if tc:
                            route_codes.append(tc)
                    aircraft = getattr(first_f, "plane_type", "") or ""

                duration = _calc_elapsed_duration(sub_flights)
                route_str = " → ".join(route_codes) if route_codes else f"{dep_code} → {dest_code}"
                label = f"{airline_code} • {route_str}" if airline_code else route_str
                if aircraft:
                    label += f" ({aircraft})"

                if isinstance(price_val, (int, float)):
                    price_str = f"₹{int(price_val):,} (total for {total_pax} pax)"
                elif price_val:
                    price_str = str(price_val)
                else:
                    price_str = "Check live fare"

                formatted_flights.append({
                    "flight_number": label,
                    "airline": airline,
                    "price": price_str,
                    "departure": dep_code,
                    "destination": dest_code,
                    "departure_time": dept_time or "See Google Flights",
                    "arrival_time": arr_time or "See Google Flights",
                    "duration": duration or "See Google Flights",
                    "stops": max(0, len(sub_flights) - 1),
                    "url": booking_url,
                    "source": "Google Flights",
                    "verified": True,
                })
            except Exception as format_err:
                logger.warning(f"Error formatting single flight item: {format_err}")

        logger.info(f"Retrieved {len(formatted_flights)} LIVE flights from Google Flights.")
        return formatted_flights, booking_url
    except Exception as e:
        logger.error(f"Error querying live Google Flights: {e}")
        return [], booking_url


@tool(name="get_flights", show_result=True, tool_hooks=[logger_hook])
def get_google_flights(
    departure: str,
    destination: str,
    date: str,
    trip: Literal["one-way", "round-trip"] = "one-way",
    adults: int = 1,
    children: int = 0,
    cabin_class: Literal["first", "business", "premium-economy", "economy"] = "economy",
) -> List[Any]:
    """
    Get verified live flights from Google Flights.

    :param departure: Departure city or IATA code (e.g., 'DEL', 'Delhi', 'JFK', 'Mumbai')
    :param destination: Destination city or IATA code (e.g., 'GOI', 'Goa', 'Tokyo', 'BOM')
    :param date: Date of the flight in format 'YYYY-MM-DD'
    :param trip: 'one-way' or 'round-trip'
    :param adults: Number of adults
    :param children: Number of children
    :param cabin_class: 'first', 'business', 'premium-economy', or 'economy'
    :return: Verified live flight options or empty notice
    """
    flights, booking_url = fetch_live_google_flights(
        departure=departure,
        destination=destination,
        date=date,
        trip=trip,
        adults=adults,
        children=children,
        cabin_class=cabin_class,
    )
    if flights:
        return flights
    return [f"Live Google Flights lookup unavailable for this route/date. Search directly at: {booking_url}"]
