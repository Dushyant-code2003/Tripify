import time
from typing import Any, Dict, List, Optional, Tuple
from urllib.parse import quote

import requests
from loguru import logger

NOMINATIM_URL = "https://nominatim.openstreetmap.org/search"
HEADERS = {
    "User-Agent": "TripifyApp/1.0 (+https://tripify-chi.vercel.app; contact: tripify)"
}

_GENERIC_NAMES = {
    "hotel",
    "resort",
    "guest house",
    "guesthouse",
    "hostel",
    "motel",
    "restaurant",
    "cafe",
    "café",
    "bar",
    "fast food",
    "food",
    "dhaba",
    "lodge",
    "inn",
    "rooms",
}

_LODGING_TYPES = {"hotel", "resort", "guest_house", "hostel", "motel", "apartment", "chalet"}
_DINING_TYPES = {"restaurant", "cafe", "fast_food", "bakery", "pub", "food_court"}


def _clean_name(name: str) -> str:
    return (name or "").strip()


def _is_valid_place_name(name: str) -> bool:
    low = name.strip().lower()
    if len(low) < 3:
        return False
    if low in _GENERIC_NAMES:
        return False
    return True


def _format_address(item: Dict[str, Any]) -> str:
    display = (item.get("display_name") or "").strip()
    name = _clean_name(item.get("name", ""))
    if name and display.lower().startswith(name.lower() + ","):
        display = display[len(name) + 1 :].strip()
    parts = [p.strip() for p in display.split(",") if p.strip()]
    return ", ".join(parts[:6]) if parts else display


def _maps_url(name: str, lat: Optional[str], lon: Optional[str]) -> str:
    if lat and lon:
        return f"https://www.google.com/maps/search/?api=1&query={lat},{lon}"
    return f"https://www.google.com/maps/search/?api=1&query={quote(name)}"


def geocode_destination(destination: str) -> Optional[Tuple[str, str]]:
    """Return (display_name, viewbox_str) where viewbox is 'west,north,east,south'."""
    if not destination:
        return None
    try:
        resp = requests.get(
            NOMINATIM_URL,
            params={"q": destination, "format": "jsonv2", "limit": 1},
            headers=HEADERS,
            timeout=10,
        )
        resp.raise_for_status()
        results = resp.json()
        if not results:
            return None
        top = results[0]
        south, north, west, east = top["boundingbox"]
        # Slightly guard degenerate point boxes
        if abs(float(north) - float(south)) < 0.02:
            south = str(float(south) - 0.08)
            north = str(float(north) + 0.08)
        if abs(float(east) - float(west)) < 0.02:
            west = str(float(west) - 0.08)
            east = str(float(east) + 0.08)
        viewbox = f"{west},{north},{east},{south}"
        return top.get("display_name", destination), viewbox
    except Exception as e:
        logger.warning(f"Nominatim geocode failed for '{destination}': {e}")
        return None


def _build_kayak_hotel_url(
    destination: str,
    check_in: str,
    check_out: str,
    adults: int = 1,
    children: int = 0,
    rooms: int = 1,
) -> str:
    dest_slug = quote(destination.strip())
    ci = (check_in or "").split("T")[0]
    co = (check_out or "").split("T")[0]
    url = f"https://www.kayak.com/hotels/{dest_slug}"
    if ci and co:
        url += f"/{ci}/{co}"
    url += f"/{max(1, adults)}adults"
    if children > 0:
        url += f"/{children}children"
    if rooms > 1:
        url += f"/{rooms}rooms"
    url += "?sort=userrating_b"
    return url


def fetch_verified_hotels(
    destination: str,
    check_in: str = "",
    check_out: str = "",
    adults: int = 2,
    children: int = 0,
    rooms: int = 1,
    limit: int = 5,
    viewbox: Optional[str] = None,
) -> Tuple[List[Dict[str, Any]], str]:
    """Fetch real lodging properties inside the destination bounding box via OpenStreetMap."""
    kayak_url = _build_kayak_hotel_url(destination, check_in, check_out, adults, children, rooms)
    if not viewbox:
        geo = geocode_destination(destination)
        if not geo:
            return [], kayak_url
        _, viewbox = geo

    seen = set()
    hotels: List[Dict[str, Any]] = []

    for term in ("hotel", "resort"):
        if len(hotels) >= limit:
            break
        try:
            time.sleep(1.0)  # respect Nominatim usage policy
            resp = requests.get(
                NOMINATIM_URL,
                params={
                    "q": term,
                    "format": "jsonv2",
                    "viewbox": viewbox,
                    "bounded": 1,
                    "addressdetails": 1,
                    "extratags": 1,
                    "limit": 12,
                },
                headers=HEADERS,
                timeout=12,
            )
            resp.raise_for_status()
            items = resp.json()
        except Exception as e:
            logger.warning(f"Nominatim hotel lookup failed for '{term}' in '{destination}': {e}")
            continue

        for item in items:
            if len(hotels) >= limit:
                break
            place_type = (item.get("type") or "").lower()
            if place_type not in _LODGING_TYPES:
                continue
            name = _clean_name(item.get("name", ""))
            if not _is_valid_place_name(name):
                continue
            key = name.lower()
            if key in seen:
                continue
            seen.add(key)

            extratags = item.get("extratags") or {}
            address = _format_address(item)
            website = (extratags.get("website") or extratags.get("contact:website") or "").strip()
            if website and not website.startswith(("http://", "https://")):
                website = f"https://{website}"
            url = website or _maps_url(f"{name}, {destination}", item.get("lat"), item.get("lon"))

            stars = (extratags.get("stars") or "").strip()
            rating = f"{stars}★" if stars else ""

            amenities: List[str] = []
            if extratags.get("internet_access") in {"yes", "wlan", "wifi"}:
                amenities.append("Wi-Fi")
            if extratags.get("swimming_pool") == "yes":
                amenities.append("Swimming Pool")
            if extratags.get("air_conditioning") == "yes":
                amenities.append("Air Conditioning")
            if extratags.get("restaurant") == "yes":
                amenities.append("On-site Restaurant")
            if extratags.get("wheelchair") == "yes":
                amenities.append("Wheelchair Accessible")
            if extratags.get("parking") == "yes":
                amenities.append("Parking")
            if not amenities:
                amenities = ["Verified OSM listing"]

            phone = (extratags.get("phone") or extratags.get("contact:phone") or "").strip()
            desc = f"Verified {place_type.replace('_', ' ')} located at {address}."
            if phone:
                desc += f" Contact: {phone}."
            desc += " Check live room rates and availability via the link or Kayak."

            hotels.append({
                "hotel_name": name,
                "price": "Check live rates",
                "rating": rating,
                "address": address,
                "amenities": amenities,
                "description": desc,
                "url": url,
                "source": "OpenStreetMap",
                "verified": True,
            })

    logger.info(f"Verified {len(hotels)} real hotels for '{destination}' via OpenStreetMap.")
    return hotels, kayak_url


def fetch_verified_restaurants(
    destination: str,
    limit: int = 5,
    viewbox: Optional[str] = None,
) -> List[Dict[str, Any]]:
    """Fetch real restaurants/cafes inside the destination bounding box via OpenStreetMap."""
    if not viewbox:
        geo = geocode_destination(destination)
        if not geo:
            return []
        _, viewbox = geo

    seen = set()
    restaurants: List[Dict[str, Any]] = []

    for term in ("restaurant", "cafe"):
        if len(restaurants) >= limit:
            break
        try:
            time.sleep(1.0)
            resp = requests.get(
                NOMINATIM_URL,
                params={
                    "q": term,
                    "format": "jsonv2",
                    "viewbox": viewbox,
                    "bounded": 1,
                    "addressdetails": 1,
                    "extratags": 1,
                    "limit": 12,
                },
                headers=HEADERS,
                timeout=12,
            )
            resp.raise_for_status()
            items = resp.json()
        except Exception as e:
            logger.warning(f"Nominatim dining lookup failed for '{term}' in '{destination}': {e}")
            continue

        for item in items:
            if len(restaurants) >= limit:
                break
            place_type = (item.get("type") or "").lower()
            if place_type not in _DINING_TYPES:
                continue
            name = _clean_name(item.get("name", ""))
            if not _is_valid_place_name(name):
                continue
            key = name.lower()
            if key in seen:
                continue
            seen.add(key)

            extratags = item.get("extratags") or {}
            address = _format_address(item)
            website = (extratags.get("website") or extratags.get("contact:website") or "").strip()
            if website and not website.startswith(("http://", "https://")):
                website = f"https://{website}"
            url = website or _maps_url(f"{name}, {destination}", item.get("lat"), item.get("lon"))

            desc_parts = [f"Verified {place_type.replace('_', ' ')} in {destination}."]
            cuisine = (extratags.get("cuisine") or "").replace(";", ", ").strip()
            if cuisine:
                desc_parts.append(f"Cuisine: {cuisine}.")
            hours = (extratags.get("opening_hours") or "").strip()
            if hours:
                desc_parts.append(f"Hours: {hours}.")
            phone = (extratags.get("phone") or extratags.get("contact:phone") or "").strip()
            if phone:
                desc_parts.append(f"Phone: {phone}.")

            restaurants.append({
                "name": name,
                "description": " ".join(desc_parts),
                "location": address,
                "url": url,
                "source": "OpenStreetMap",
                "verified": True,
            })

    logger.info(f"Verified {len(restaurants)} real restaurants for '{destination}' via OpenStreetMap.")
    return restaurants
