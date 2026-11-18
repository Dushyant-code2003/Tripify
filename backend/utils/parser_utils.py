import re
from typing import List, Dict, Any

def clean_cell(text: str) -> str:
    """Strip markdown formatting from table cells."""
    if not text:
        return ""
    t = re.sub(r"\*\*([^*]+)\*\*", r"\1", text)
    t = re.sub(r"\*([^*]+)\*", r"\1", t)
    t = re.sub(r"`([^`]+)`", r"\1", t)
    return t.strip()

def parse_flights_from_markdown(flight_text: str) -> List[Dict[str, Any]]:
    flights = []
    lines = flight_text.splitlines()
    in_table = False
    headers = []
    
    for line in lines:
        line_str = line.strip()
        if line_str.startswith("|") and line_str.endswith("|"):
            parts = [clean_cell(p) for p in line_str.strip("|").split("|")]
            # Only match header if we haven't found headers yet
            if not headers and (
                any("airline" in p.lower() for p in parts)
                and any(col in p.lower() for p in parts for col in ["flight", "price", "duration", "departure"])
            ):
                in_table = True
                headers = [p.lower() for p in parts]
                continue
            if in_table and any("---" in p for p in parts):
                continue
            if in_table and len(parts) >= 4:
                row_dict = {}
                for h, val in zip(headers, parts):
                    row_dict[h] = val
                
                flight_no = ""
                airline = ""
                price = ""
                dept = ""
                arr = ""
                dur = ""
                stops = 0
                
                for k, v in row_dict.items():
                    if "flight number" in k or "flight #" in k:
                        flight_no = v
                    elif "airline" in k:
                        airline = v
                    elif "price" in k or "cost" in k:
                        price = v
                    elif "departure" in k:
                        dept = v
                    elif "arrival" in k:
                        arr = v
                    elif "duration" in k:
                        dur = v
                    elif "stop" in k:
                        if "non" in v.lower() or "0" in v or "direct" in v.lower():
                            stops = 0
                        else:
                            digits = re.findall(r"\d+", v)
                            stops = int(digits[0]) if digits else 1
                            
                if airline or flight_no:
                    url = ""
                    url_match = re.search(r"\[([^\]]+)\]\((https?://[^\)]+)\)", line)
                    if url_match:
                        url = url_match.group(2)
                    flights.append({
                        "flight_number": flight_no or "Direct Flight",
                        "airline": airline or "Commercial Airline",
                        "price": price or "Check current rates",
                        "departure_time": dept or "Scheduled",
                        "arrival_time": arr or "Scheduled",
                        "duration": dur or "Direct",
                        "stops": stops,
                        "url": url or "https://www.google.com/travel/flights"
                    })
        else:
            in_table = False

    if not flights:
        pattern = re.compile(r"[-*]\s+\*\*([^*]+)\*\*[:\s]+([^\n]+)")
        for m in pattern.finditer(flight_text):
            title = m.group(1).strip()
            details = m.group(2).strip()
            if any(term in title.lower() for term in ["air", "flight", "jal", "ana", "emirates", "airline"]):
                flights.append({
                    "flight_number": "Scheduled",
                    "airline": title,
                    "price": "Check fare",
                    "departure_time": "Scheduled",
                    "arrival_time": "Scheduled",
                    "duration": "Standard",
                    "stops": 0,
                    "url": "https://www.google.com/travel/flights"
                })

    return flights

def parse_hotels_from_markdown(hotel_text: str) -> List[Dict[str, Any]]:
    hotels = []
    lines = hotel_text.splitlines()
    in_table = False
    headers = []
    
    for line in lines:
        line_str = line.strip()
        if line_str.startswith("|") and line_str.endswith("|"):
            parts = [clean_cell(p) for p in line_str.strip("|").split("|")]
            if not headers and (
                any(col in p.lower() for p in parts for col in ["hotel name", "properties", "accommodat"])
                or (any("hotel" in p.lower() for p in parts) and any("price" in p.lower() for p in parts))
            ):
                in_table = True
                headers = [p.lower() for p in parts]
                continue
            if in_table and any("---" in p for p in parts):
                continue
            if in_table and len(parts) >= 4:
                row_dict = {}
                for h, val in zip(headers, parts):
                    row_dict[h] = val
                    
                name = ""
                price = ""
                rating = "4.5"
                address = ""
                amenities = []
                description = ""
                url = ""
                
                link_match = re.search(r"\[([^\]]+)\]\((https?://[^\)]+)\)", line)
                if link_match:
                    url = link_match.group(2)
                
                for k, v in row_dict.items():
                    if "hotel" in k or "name" in k or "property" in k:
                        name = v
                    elif "price" in k or "rate" in k or "cost" in k:
                        price = v
                    elif "rating" in k or "score" in k:
                        rating = v
                    elif "address" in k or "location" in k:
                        address = v
                    elif "amenit" in k:
                        raw_am = re.split(r"<br\s*/?>|[•\*\n]+", v)
                        amenities = [a.strip() for a in raw_am if a.strip() and len(a.strip()) > 1]
                    elif "description" in k or "overview" in k or "details" in k:
                        description = v
                        
                if name:
                    hotels.append({
                        "hotel_name": name,
                        "price": price or "Competitive Rate",
                        "rating": rating or "4.5",
                        "address": address or "City Center",
                        "amenities": amenities or ["Free Wi-Fi", "Concierge", "Air Conditioning"],
                        "description": description or f"Premier curated accommodation in {name}.",
                        "url": url or "https://www.booking.com"
                    })
        else:
            in_table = False
            
    if not hotels:
        hotel_blocks = re.split(r"(?:###|\*\*)\s*(?:\d+[\.\)]\s*)?([A-Z][A-Za-z0-9\s&'-]+(?:Hotel|Resort|Inn|Suites|Ryokan|Stay|Palace|House))", hotel_text)
        if len(hotel_blocks) > 1:
            for i in range(1, len(hotel_blocks), 2):
                hname = hotel_blocks[i].strip()
                hdesc = hotel_blocks[i+1][:300].strip() if i+1 < len(hotel_blocks) else ""
                hotels.append({
                    "hotel_name": hname,
                    "price": "Check availability",
                    "rating": "4.5",
                    "address": "Central Location",
                    "amenities": ["Spa / Wellness", "Wi-Fi", "Scenic View"],
                    "description": hdesc or f"Comfortable stay at {hname}.",
                    "url": "https://www.booking.com"
                })
                
    return hotels

def parse_days_from_markdown(itinerary_text: str) -> List[Dict[str, Any]]:
    days = []
    day_matches = list(re.finditer(r"(?:##\s*Day\s*(\d+)|\bDay\s*(\d+)\s*[:\-])", itinerary_text, re.IGNORECASE))
    
    if not day_matches:
        return days
        
    for idx, match in enumerate(day_matches):
        day_num = int(match.group(1) or match.group(2) or (idx + 1))
        start_pos = match.end()
        end_pos = day_matches[idx + 1].start() if idx + 1 < len(day_matches) else len(itinerary_text)
        block = itinerary_text[start_pos:end_pos].strip()
        
        morning = ""
        afternoon = ""
        evening = ""
        notes = ""
        
        first_line = block.splitlines()[0] if block.splitlines() else ""
        date_str = ""
        date_m = re.search(r"(\w+\s+\d{1,2}(?:,\s*\d{4})?|\d{4}-\d{2}-\d{2})", first_line)
        if date_m:
            date_str = date_m.group(1)
            
        m_match = re.search(r"\*\*(?:Morning|Morning/Afternoon)\*\*([\s\S]*?)(?=\*\*(?:Afternoon|Evening|Practical|Notes)\*\*|$)", block, re.IGNORECASE)
        if m_match:
            morning = m_match.group(1).strip()
            
        a_match = re.search(r"\*\*Afternoon\*\*([\s\S]*?)(?=\*\*(?:Evening|Practical|Notes)\*\*|$)", block, re.IGNORECASE)
        if a_match:
            afternoon = a_match.group(1).strip()
            
        e_match = re.search(r"\*\*Evening\*\*([\s\S]*?)(?=\*\*(?:Practical|Notes)\*\*|$)", block, re.IGNORECASE)
        if e_match:
            evening = e_match.group(1).strip()
            
        n_match = re.search(r"\*\*(?:Practical Notes|Notes|Tips)\*\*([\s\S]*?$)", block, re.IGNORECASE)
        if n_match:
            notes = n_match.group(1).strip()
            
        if not morning and not afternoon and not evening:
            chunk = len(block) // 3
            morning = block[:chunk].strip()
            afternoon = block[chunk: 2*chunk].strip()
            evening = block[2*chunk:].strip()
            
        days.append({
            "day": day_num,
            "date": date_str,
            "morning": morning or "Explore local landmarks and scenic sights.",
            "afternoon": afternoon or "Cultural activities, relaxation, and local cuisine.",
            "evening": evening or "Dinner, sunset views, and evening ambiance.",
            "notes": notes or "Wear comfortable walking shoes and keep travel cards handy."
        })
        
    return days

def parse_restaurants_from_markdown(restaurant_text: str) -> List[Dict[str, Any]]:
    restaurants = []
    # Match headings like ### 1. **Restaurant Name** or ### Restaurant Name
    pattern = re.compile(r"###\s*(?:\d+[\.\)]\s*)?\*{0,2}([^\n*]+)\*{0,2}([\s\S]*?)(?=###|\Z)")
    matches = pattern.findall(restaurant_text)
    
    for name, block in matches:
        clean_name = name.strip()
        if not clean_name or "market" in clean_name.lower() or "culinary" in clean_name.lower() or "recommendation" in clean_name.lower():
            continue
            
        desc = ""
        loc = ""
        url = ""
        
        cuisine_m = re.search(r"[-*]\s*\*\*Cuisine:\*\*\s*([^\n]+)", block, re.IGNORECASE)
        cuisine = cuisine_m.group(1).strip() if cuisine_m else ""
        
        loc_m = re.search(r"[-*]\s*\*\*Location:\*\*\s*([^\n]+)", block, re.IGNORECASE)
        if loc_m:
            loc = loc_m.group(1).strip()
            
        feat_m = re.search(r"[-*]\s*\*\*Special Features:\*\*\s*([^\n]+)", block, re.IGNORECASE)
        pop_m = re.search(r"[-*]\s*\*\*Popular Dishes:\*\*\s*([^\n]+)", block, re.IGNORECASE)
        
        desc_parts = []
        if cuisine:
            desc_parts.append(f"Cuisine: {cuisine}")
        if pop_m:
            desc_parts.append(f"Popular: {pop_m.group(1).strip()}")
        if feat_m:
            desc_parts.append(feat_m.group(1).strip())
            
        desc = ". ".join(desc_parts) if desc_parts else block[:200].strip()
        
        url_m = re.search(r"\[([^\]]+)\]\((https?://[^\)]+)\)", block)
        if url_m:
            url = url_m.group(2)
            
        restaurants.append({
            "name": clean_name,
            "description": desc or f"Celebrated dining experience at {clean_name}.",
            "location": loc or "City Center",
            "url": url or "https://www.google.com/maps"
        })
        
    return restaurants

def parse_attractions_from_markdown(dest_text: str) -> List[Dict[str, Any]]:
    attractions = []
    # Match numbered list like 1. **Meiji Jingu Shrine (Harajuku)** – Peaceful forest shrine...
    pattern = re.compile(r"^\s*(\d+)\.\s+\*\*([^*]+)\*\*\s*[–—-]\s*([^\n]+)", re.MULTILINE)
    for m in pattern.finditer(dest_text):
        name = m.group(2).strip()
        desc = m.group(3).strip()
        attractions.append({
            "name": name,
            "description": desc
        })
        
    if not attractions:
        # Fallback to bold bullet items
        pattern2 = re.compile(r"[-*]\s+\*\*([^*]+)\*\*[:\s–—]+([^\n]+)")
        for m in pattern2.finditer(dest_text):
            name = m.group(1).strip()
            desc = m.group(2).strip()
            if len(attractions) < 10:
                attractions.append({
                    "name": name,
                    "description": desc
                })
                
    return attractions

def build_fallback_itinerary(
    destination_text: str,
    flight_text: str,
    hotel_text: str,
    restaurant_text: str,
    itinerary_text: str,
    budget_text: str,
) -> Dict[str, Any]:
    """
    Construct a complete structured dictionary from agent markdown responses.
    """
    flights = parse_flights_from_markdown(flight_text)
    hotels = parse_hotels_from_markdown(hotel_text)
    days = parse_days_from_markdown(itinerary_text)
    restaurants = parse_restaurants_from_markdown(restaurant_text)
    attractions = parse_attractions_from_markdown(destination_text)
    
    tips = [
        "Carry local transit IC cards (such as Suica/Pasmo) for effortless subway and bus commutes.",
        "Early morning visits (7:30 - 9:00 AM) are ideal for popular shrines and viewpoints with zero queues.",
        "Reserve dining spots 1-2 days ahead during peak dinner hours.",
        "Keep digital and offline copies of booking vouchers and identification.",
        "Check local weather forecasts daily and carry a compact umbrella.",
    ]
    
    budget_insights = [
        "Budget-friendly transit: utilize local multi-day tourist subway passes or IC cards.",
        "Dining flexibility: lunch course menus offer premier culinary quality at 40-50% off dinner prices.",
        "Accommodation savings: mid-range boutique hotels in central hubs minimize daily commute fares.",
    ]
    
    return {
        "day_by_day_plan": days,
        "hotels": hotels,
        "attractions": attractions,
        "flights": flights,
        "restaurants": restaurants,
        "budget_insights": budget_insights,
        "tips": tips,
    }
