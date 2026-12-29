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
    # Normalize narrow no-break spaces and <br> tags safely
    normalized = itinerary_text.replace("\u202f", " ").replace("\xa0", " ")
    # Stop before top-level Practical Notes / Final Tips / Summary sections
    normalized = re.split(
        r"\n#{1,3}\s*(?:[\U00010000-\U0010ffff\u2600-\u27bf]\s*)?(?:Practical\s+Notes|Final\s+Tips|Additional\s+Tips|General\s+Tips|Packing|Safety|Summary)\b",
        normalized,
        maxsplit=1,
        flags=re.IGNORECASE,
    )[0]

    day_matches = list(re.finditer(r"(?:^|\n)#{2,3}\s*(?:[^\w\n]{0,6}\s*)?Day\s*(\d+)\b[^\n]*", normalized, re.IGNORECASE))
    if not day_matches:
        day_matches = list(re.finditer(r"\bDay\s*(\d+)\s*[:\-–—]", normalized, re.IGNORECASE))
    if not day_matches:
        return days

    for idx, match in enumerate(day_matches):
        day_num = int(match.group(1) or (idx + 1))
        header_line = match.group(0).strip()
        start_pos = match.end()
        end_pos = day_matches[idx + 1].start() if idx + 1 < len(day_matches) else len(normalized)
        block = normalized[start_pos:end_pos].strip()
        # Strip trailing horizontal rules or orphan section headers
        block = re.sub(r"(\n\s*---\s*|\n\s*#{1,3}\s*[^\n]*$)+$", "", block).strip()

        # Only extract real full dates (YYYY-MM-DD, Feb 12, 2027, or 12 Feb 2027)
        date_str = ""
        date_m = re.search(
            r"(\d{4}-\d{2}-\d{2}|(?:jan|feb|mar|apr|may|jun|jul|aug|sep|oct|nov|dec)[a-z]*\s+\d{1,2},?\s+\d{4}|\d{1,2}\s+(?:jan|feb|mar|apr|may|jun|jul|aug|sep|oct|nov|dec)[a-z]*,?\s+\d{4})",
            header_line,
            re.IGNORECASE,
        )
        if date_m:
            date_str = date_m.group(1).strip()

        morning = ""
        afternoon = ""
        evening = ""
        notes = ""

        # Support both ### Morning / ## Morning and **Morning** headings
        def match_section(label_regex: str) -> str:
            pat = (
                rf"(?:^|\n)(?:#{{2,4}}\s*|\*\*)(?:[^\w\n*]{{0,4}}\s*)?{label_regex}"
                rf"(?:/[^\n*]*)?\**\s*:?\s*([\s\S]*?)"
                rf"(?=(?:\n(?:#{{2,4}}\s*|\*\*)(?:[^\w\n*]{{0,4}}\s*)?(?:Morning|Afternoon|Evening|Night|Practical|Notes|Tips)\b)|\Z)"
            )
            found = re.search(pat, block, re.IGNORECASE)
            return found.group(1).strip() if found else ""

        morning = match_section("Morning")
        afternoon = match_section("Afternoon")
        evening = match_section("(?:Evening|Night)")
        notes = match_section("(?:Practical Notes|Notes|Insider Tip|Tips)")

        # If content is a Markdown table or bullet list without Morning/Afternoon/Evening headings,
        # split cleanly on WHOLE lines / table rows (never mid-word!)
        if not morning and not afternoon and not evening:
            clean_lines = [l.strip() for l in block.splitlines() if l.strip() and not l.strip().startswith("---")]
            # Convert table rows into clean readable bullets
            bullets = []
            for l in clean_lines:
                if l.startswith("|") and l.endswith("|"):
                    cells = [clean_cell(c.replace("<br>", " • ").replace("<br/>", " • ")) for c in l.strip("|").split("|")]
                    if any(set(c.replace(":", "").replace("-", "").strip()) == set() for c in cells) or any(h in cells[0].lower() for h in ["time", "slot", "period"]):
                        continue
                    bullets.append(" — ".join(c for c in cells if c))
                else:
                    bullets.append(l.replace("<br>", "\n").replace("<br/>", "\n"))
            if bullets:
                n = len(bullets)
                t1 = max(1, (n + 2) // 3)
                t2 = max(t1, (2 * n + 2) // 3)
                morning = "\n\n".join(bullets[:t1])
                afternoon = "\n\n".join(bullets[t1:t2])
                evening = "\n\n".join(bullets[t2:])

        def tidy(s: str) -> str:
            out = re.sub(r"<br\s*/?>", " • ", s, flags=re.IGNORECASE)
            out = re.sub(r"^\s*\*\*\s*:?\s*", "", out)
            return out.strip()

        days.append({
            "day": day_num,
            "date": date_str,
            "morning": tidy(morning) or "Explore local landmarks and scenic sights.",
            "afternoon": tidy(afternoon) or "Cultural activities, relaxation, and local cuisine.",
            "evening": tidy(evening) or "Dinner, sunset views, and evening ambiance.",
            "notes": tidy(notes) or "Wear comfortable walking shoes and keep bookings handy.",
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
        "Keep digital and offline copies of flight tickets, hotel vouchers, and ID proofs.",
        "Visit popular landmarks early in the morning or late afternoon to avoid peak crowds.",
        "Use local transit apps, passes, or pre-booked airport transfers for smoother commutes.",
        "Reserve popular restaurants a day or two ahead during weekends and dinner peaks.",
        "Check the local weather forecast daily and pack accordingly.",
    ]

    budget_insights = [
        "Book intercity transit and stays early to lock in better rates during peak dates.",
        "Mix signature dining spots with local cafes and lunch menus to balance food spend.",
        "Stay in a well-connected central neighborhood to cut down daily cab/commute costs.",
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
