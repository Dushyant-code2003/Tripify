from datetime import datetime, timezone
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from models.trip_db import TripPlanStatus, TripPlanOutput
from models.travel_plan import (
    TravelPlanAgentRequest,
    TravelPlanRequest,
    TravelPlanTeamResponse,
)
from loguru import logger
from agents.team import trip_planning_team
import json
import time
from agents.structured_output import convert_to_model
from repository.trip_plan_repository import (
    create_trip_plan_status,
    update_trip_plan_status,
    get_trip_plan_status,
    create_trip_plan_output,
    delete_trip_plan_outputs,
)
from agents.destination import destination_agent
from agents.itinerary import itinerary_agent
from agents.flight import flight_search_agent
from agents.hotel import hotel_search_agent
from agents.food import dining_agent
from agents.budget import budget_agent
from tools.google_flight import fetch_live_google_flights
from tools.places_lookup import (
    geocode_destination,
    fetch_verified_hotels,
    fetch_verified_restaurants,
)


def travel_request_to_markdown(data: TravelPlanRequest) -> str:
    # Map of travel vibes to their descriptions
    travel_vibes = {
        "relaxing": "a peaceful retreat focused on wellness, spa experiences, and leisurely activities",
        "adventure": "thrilling experiences including hiking, water sports, and adrenaline activities",
        "romantic": "intimate experiences with private dining, couples activities, and scenic spots",
        "cultural": "immersive experiences with local traditions, museums, and historical sites",
        "food-focused": "culinary experiences including cooking classes, food tours, and local cuisine",
        "nature": "outdoor experiences with national parks, wildlife, and scenic landscapes",
        "photography": "photogenic locations with scenic viewpoints, cultural sites, and natural wonders",
    }

    # Map of travel styles to their descriptions
    travel_styles = {
        "backpacker": "budget-friendly accommodations, local transportation, and authentic experiences",
        "comfort": "mid-range hotels, convenient transportation, and balanced comfort-value ratio",
        "luxury": "premium accommodations, private transfers, and exclusive experiences",
        "eco-conscious": "sustainable accommodations, eco-friendly activities, and responsible tourism",
    }

    # Map of pace levels (0-5) to their descriptions
    pace_levels = {
        0: "1-2 activities per day with plenty of free time and flexibility",
        1: "2-3 activities per day with significant downtime between activities",
        2: "3-4 activities per day with balanced activity and rest periods",
        3: "4-5 activities per day with moderate breaks between activities",
        4: "5-6 activities per day with minimal downtime",
        5: "6+ activities per day with back-to-back scheduling",
    }

    def format_date(date_str: str, is_picker: bool) -> str:
        if not date_str:
            return "Not specified"
        if is_picker:
            try:
                dt = datetime.fromisoformat(date_str.replace("Z", "+00:00"))
                return dt.strftime("%B %d, %Y")
            except ValueError:
                return date_str
        return date_str.strip()

    date_type = data.date_input_type
    is_picker = date_type == "picker"
    start_date = format_date(data.travel_dates.start, is_picker)
    end_date = format_date(data.travel_dates.end, is_picker)
    date_range = (
        f"between {start_date} and {end_date}"
        if end_date and end_date != "Not specified"
        else start_date
    )

    vibes = data.vibes
    vibes_descriptions = [travel_vibes.get(v, v) for v in vibes]

    lines = [
        f"# 🧳 Travel Plan Request",
        "",
        "## 📍 Trip Overview",
        f"- **Traveler:** {data.name.title() if data.name else 'Unnamed Traveler'}",
        f"- **Route:** {data.starting_location.title()} → {data.destination.title()}",
        f"- **Duration:** {data.duration} days ({date_range})",
        "",
        "## 👥 Travel Group",
        f"- **Group Size:** {data.adults} adults, {data.children} children",
        f"- **Traveling With:** {data.traveling_with or 'Not specified'}",
        f"- **Age Groups:** {', '.join(data.age_groups) or 'Not specified'}",
        f"- **Rooms Needed:** {data.rooms or 'Not specified'}",
        "",
        "## 💰 Budget & Preferences",
        f"- **Budget per person:** {data.budget} {data.budget_currency} ({'Flexible' if data.budget_flexible else 'Fixed'})",
        f"- **Travel Style:** {travel_styles.get(data.travel_style, data.travel_style or 'Not specified')}",
        f"- **Preferred Pace:** {', '.join([pace_levels.get(p, str(p)) for p in data.pace]) or 'Not specified'}",
        "",
        "## ✨ Trip Preferences",
    ]

    if vibes_descriptions:
        lines.append("- **Travel Vibes:**")
        for vibe in vibes_descriptions:
            lines.append(f"  - {vibe}")
    else:
        lines.append("- **Travel Vibes:** Not specified")

    if data.priorities:
        lines.append(f"- **Top Priorities:** {', '.join(data.priorities)}")
    if data.interests:
        lines.append(f"- **Interests:** {data.interests}")

    lines.extend(
        [
            "",
            "## 🗺️ Destination Context",
            f"- **Previous Visit:** {data.been_there_before.capitalize() if data.been_there_before else 'Not specified'}",
            f"- **Loved Places:** {data.loved_places or 'Not specified'}",
            f"- **Additional Notes:** {data.additional_info or 'Not specified'}",
        ]
    )

    return "\n".join(lines)


import os
import re
import asyncio

def clean_agent_output(text: str) -> str:
    """Strip leaked Python tool-output prefixes or bare URLs glued to headings."""
    if not text:
        return ""
    cleaned = text.strip()
    while re.match(r"^\[\s*\{[\s\S]*?\}\s*\]", cleaned):
        nxt = re.sub(r"^\[\s*\{[\s\S]*?\}\s*\]\s*", "", cleaned, count=1)
        if nxt == cleaned:
            break
        cleaned = nxt
    cleaned = re.sub(r"^(?:https?://[^\s*#]+)+(?=\*\*|#|[A-Z])", "", cleaned, flags=re.IGNORECASE).lstrip()
    cleaned = re.sub(r"<br\s*/?>", " • ", cleaned, flags=re.IGNORECASE)
    # Remove stray lone '**' or '>**' lines
    cleaned = re.sub(r"(?m)^\s*>?\s*\*\*\s*$", "", cleaned)
    return cleaned.strip()


def extract_content(agent_response) -> str:
    """Safely extract generated text from an Agno agent response."""
    if hasattr(agent_response, "content") and agent_response.content:
        return clean_agent_output(str(agent_response.content))
    if hasattr(agent_response, "messages") and agent_response.messages:
        for m in reversed(agent_response.messages):
            if getattr(m, "role", "") == "assistant" and getattr(m, "content", ""):
                return clean_agent_output(str(m.content))
    return clean_agent_output(str(agent_response))


async def safe_agent_run(
    agent,
    prompt: str,
    agent_name: str = "Agent",
    max_retries: int = 2,
    retry_delay: float = 3.0,
    timeout_seconds: float = 90.0,
) -> str:
    """Run an agent safely with timeout, retries on transient errors, and graceful fallback."""
    for attempt in range(1, max_retries + 1):
        try:
            logger.info(f"Executing {agent_name} (Attempt {attempt}/{max_retries})...")
            response = await asyncio.wait_for(agent.arun(prompt), timeout=timeout_seconds)
            content = extract_content(response)

            # Validate that output is not an error object string
            if content and not ("<bound method" in content or "Service Unavailable" in content or "RESOURCE_EXHAUSTED" in content):
                logger.info(f"{agent_name} generated {len(content)} characters of research.")
                await asyncio.sleep(1.0)  # brief breathing delay for rate limits
                return content

            logger.warning(f"{agent_name} returned error or unready response. Retrying in {retry_delay}s...")
        except asyncio.TimeoutError:
            logger.warning(f"{agent_name} timed out after {timeout_seconds}s. Retrying in {retry_delay}s...")
        except Exception as e:
            logger.warning(f"{agent_name} encountered error ({e}). Retrying in {retry_delay}s...")

        if attempt < max_retries:
            await asyncio.sleep(retry_delay)

    return f"Research recommendations for {agent_name} are being prepared."


async def generate_travel_plan(request: TravelPlanAgentRequest) -> str:
    """Generate a travel plan based on the request and log status/output to database."""
    trip_plan_id = request.trip_plan_id
    logger.info(f"Generating travel plan for tripPlanId: {trip_plan_id}")

    # Get or create status entry using repository functions
    status_entry = await get_trip_plan_status(trip_plan_id)
    if not status_entry:
        status_entry = await create_trip_plan_status(
            trip_plan_id=trip_plan_id, status="pending"
        )

    # Update status to processing
    status_entry = await update_trip_plan_status(
        trip_plan_id=trip_plan_id,
        status="processing",
        current_step="Initializing travel plan generation",
        started_at=datetime.now(timezone.utc),
    )

    try:
        travel_request_md = travel_request_to_markdown(request.travel_plan)
        logger.info(f"Travel request markdown: {travel_request_md}")

        # Update status for AI team generation
        await update_trip_plan_status(
            trip_plan_id=trip_plan_id,
            status="processing",
            current_step="Generating plan with Tripify AI agents",
        )

        last_response_content = ""
        time_start = time.time()

        # Update status for AI team generation
        await update_trip_plan_status(
            trip_plan_id=trip_plan_id,
            status="processing",
            current_step="Researching about the destination",
        )

        # Destination Research
        dest_text = await safe_agent_run(
            destination_agent,
            f"""
            Please research about the destination {request.travel_plan.destination}

            Below are user's travel request:
            {travel_request_md}

            Provide a very detailed research about the destination, its attractions, activities, and other relevant information that user might be interested in.

            Give 10 attractions/activities that user might be interested in.
            """,
            agent_name="Destination Explorer Agent"
        )
        logger.info(f"Destination research response: {dest_text[:300]}...")

        last_response_content = f"""
        ## Destination Attractions:
        ---
        {dest_text}
        ---
"""

        # ── Pre-fetch REAL verified live data in Python (zero LLM hallucination) ──
        dest_name = request.travel_plan.destination
        origin_name = request.travel_plan.starting_location
        start_date_raw = request.travel_plan.travel_dates.start or ""
        end_date_raw = request.travel_plan.travel_dates.end or ""

        verified_flights, flights_booking_url = fetch_live_google_flights(
            departure=origin_name,
            destination=dest_name,
            date=start_date_raw,
            trip="one-way",
            adults=request.travel_plan.adults,
            children=request.travel_plan.children,
            cabin_class="economy",
            limit=5,
        )
        geo = geocode_destination(dest_name)
        viewbox = geo[1] if geo else None
        verified_hotels, kayak_hotels_url = fetch_verified_hotels(
            destination=dest_name,
            check_in=start_date_raw,
            check_out=end_date_raw,
            adults=request.travel_plan.adults,
            children=request.travel_plan.children,
            rooms=request.travel_plan.rooms,
            limit=5,
            viewbox=viewbox,
        )
        verified_restaurants = fetch_verified_restaurants(
            destination=dest_name,
            limit=5,
            viewbox=viewbox,
        )
        logger.info(
            f"Pre-fetched verified data: flights={len(verified_flights)}, hotels={len(verified_hotels)}, restaurants={len(verified_restaurants)}"
        )

        # Update status for AI team generation
        await update_trip_plan_status(
            trip_plan_id=trip_plan_id,
            status="processing",
            current_step="Searching for the best flights",
        )
        # Flight Search — grounded strictly in live Google Flights results
        if verified_flights:
            flight_data_md = json.dumps(verified_flights, indent=2, ensure_ascii=False)
            flight_prompt = f"""
            Summarize and compare ONLY these VERIFIED LIVE Google Flights results for the user's travel request:
            {travel_request_md}

            VERIFIED LIVE FLIGHTS (Google Flights):
            {flight_data_md}

            Direct Google Flights link: {flights_booking_url}

            STRICT RULES:
            - ONLY discuss the airlines, routes, times, durations, stops, and prices shown in VERIFIED LIVE FLIGHTS above.
            - NEVER invent flight numbers, prices, times, or airlines (do NOT mention defunct airlines such as GoAir / Go First).
            - Present a clean Markdown comparison table and practical booking tips.
            - Note clearly that the quoted prices are live total fares for all travelers in the request.
            """
        else:
            flight_prompt = f"""
            Live Google Flights data was unavailable for this route/date.
            Travel request:
            {travel_request_md}

            Direct Google Flights search link: {flights_booking_url}

            STRICT RULES:
            - State honestly that live flight fares could not be retrieved automatically.
            - Do NOT invent specific flight numbers, prices, departure/arrival times, or mention defunct airlines (e.g., GoAir / Go First).
            - Give general guidance on checking live fares at {flights_booking_url}.
            """
        flight_text = await safe_agent_run(
            flight_search_agent,
            flight_prompt,
            agent_name="Flight Search Assistant"
        )
        logger.info(f"Flight search response: {flight_text[:300]}...")

        last_response_content += f"""
        ## Flight recommendations:
        ---
        {flight_text}
        ---
        """

        # Update status for AI team generation
        await update_trip_plan_status(
            trip_plan_id=trip_plan_id,
            status="processing",
            current_step="Searching for the best hotels",
        )
        # Hotel Search — grounded strictly in verified OpenStreetMap listings
        if verified_hotels:
            hotel_data_md = json.dumps(verified_hotels, indent=2, ensure_ascii=False)
            hotel_prompt = f"""
            Present and recommend ONLY the VERIFIED REAL HOTELS below (sourced from OpenStreetMap) for the user's travel request:
            {travel_request_md}

            VERIFIED HOTELS (OpenStreetMap):
            {hotel_data_md}

            Live Kayak hotel search link for exact nightly prices & ratings: {kayak_hotels_url}

            STRICT RULES:
            - ONLY list the hotels provided above with their EXACT names, addresses, and URLs.
            - NEVER invent fake hotel names, fake addresses, fake URLs, fake star ratings, or made-up nightly prices.
            - Clearly advise travelers to check live rates/availability on Kayak: {kayak_hotels_url}.
            """
        else:
            hotel_prompt = f"""
            No verified hotel records were returned automatically for {dest_name}.
            Travel request:
            {travel_request_md}

            Live Kayak hotel search link: {kayak_hotels_url}

            STRICT RULES:
            - Do NOT invent specific addresses, ratings, prices, or booking URLs.
            - Suggest suitable neighborhoods in {dest_name} and link directly to {kayak_hotels_url}.
            """
        hotel_text = await safe_agent_run(
            hotel_search_agent,
            hotel_prompt,
            agent_name="Hotel Search Assistant"
        )
        last_response_content += f"""
        ## Hotel recommendations:
        ---
        {hotel_text}
        ---
        """

        logger.info(f"Hotel search response: {hotel_text[:300]}...")

        # Update status for AI team generation
        await update_trip_plan_status(
            trip_plan_id=trip_plan_id,
            status="processing",
            current_step="Searching for the best restaurants",
        )
        # Restaurant Search — grounded strictly in verified OpenStreetMap listings
        if verified_restaurants:
            rest_data_md = json.dumps(verified_restaurants, indent=2, ensure_ascii=False)
            rest_prompt = f"""
            Present and guide the traveler through ONLY these VERIFIED REAL RESTAURANTS/CAFES (sourced from OpenStreetMap):
            {travel_request_md}

            VERIFIED RESTAURANTS (OpenStreetMap):
            {rest_data_md}

            STRICT RULES:
            - ONLY recommend restaurants/cafes from the verified list above using their EXACT names, addresses, and URLs.
            - NEVER swap neighborhoods, fabricate addresses, invent prices, or invent fake URLs.
            - Add helpful regional cuisine notes and dining tips clearly separated from the verified venue facts.
            """
        else:
            rest_prompt = f"""
            No verified restaurant records were returned automatically for {dest_name}.
            Travel request:
            {travel_request_md}

            STRICT RULES:
            - Focus on regional dishes, food markets, and dining etiquette without inventing fake addresses or URLs.
            """
        rest_text = await safe_agent_run(
            dining_agent,
            rest_prompt,
            agent_name="Culinary & Dining Guide"
        )
        last_response_content += f"""
        ## Restaurant recommendations:
        ---
        {rest_text}
        ---
        """

        logger.info(f"Restaurant search response: {rest_text[:300]}...")

        # Update status for AI team generation
        await update_trip_plan_status(
            trip_plan_id=trip_plan_id,
            status="processing",
            current_step="Creating the day-by-day itinerary",
        )
        # Itinerary
        itin_text = await safe_agent_run(
            itinerary_agent,
            f"""
            Please create a detailed day-by-day itinerary for a trip to {request.travel_plan.destination} for user's travel request:
            {travel_request_md}

            Based on the following information:
            {last_response_content}
            """,
            agent_name="Itinerary Specialist"
        )
        logger.info(f"Itinerary response: {itin_text[:300]}...")

        last_response_content += f"""
        ## Day-by-day itinerary:
        ---
        {itin_text}
        ---
        """

        # Update status for AI team generation
        await update_trip_plan_status(
            trip_plan_id=trip_plan_id,
            status="processing",
            current_step="Optimizing the budget",
        )
        # Budget
        budget_text = await safe_agent_run(
            budget_agent,
            f"""
            Please optimize the budget according to the user's travel request:
            {travel_request_md}

            Based on the following information:
            {last_response_content}
            """,
            agent_name="Budget Optimization Specialist"
        )
        logger.info(f"Budget response: {budget_text[:300]}...")

        time_end = time.time()
        logger.info(f"Total time taken: {time_end - time_start:.2f} seconds")

        # Update status for response conversion
        await update_trip_plan_status(
            trip_plan_id=trip_plan_id,
            status="processing",
            current_step="Adding finishing touches",
        )

        json_response_output = "{}"
        if os.getenv("USE_LLM_STRUCTURED_OUTPUT", "false").lower() == "true":
            json_response_output = await convert_to_model(
                last_response_content, TravelPlanTeamResponse
            )
            logger.info(f"Converted Structured Response: {json_response_output[:500]}...")
        else:
            logger.info("Using fast deterministic Markdown parser for structured output.")

        # Robust check & deterministic enrichment from agent research
        try:
            from utils.parser_utils import build_fallback_itinerary
            parsed_data = {}
            if json_response_output and json_response_output != "{}":
                parsed_data = json.loads(json_response_output)
                
            fallback_data = build_fallback_itinerary(
                destination_text=dest_text,
                flight_text=flight_text,
                hotel_text=hotel_text,
                restaurant_text=rest_text,
                itinerary_text=itin_text,
                budget_text=budget_text,
            )
            
            if not isinstance(parsed_data, dict) or not parsed_data:
                parsed_data = fallback_data
            else:
                for k in ["hotels", "flights", "day_by_day_plan", "restaurants", "attractions", "tips", "budget_insights"]:
                    if not parsed_data.get(k):
                        parsed_data[k] = fallback_data.get(k, [])

            # ALWAYS prefer Python-verified live records over any LLM-generated/parsed entries
            parsed_data["flights"] = verified_flights
            if verified_hotels:
                parsed_data["hotels"] = verified_hotels
            if verified_restaurants:
                parsed_data["restaurants"] = verified_restaurants

            json_response_output = json.dumps(parsed_data, indent=2)
            logger.info(
                f"Final Verified Structured Response: flights={len(parsed_data.get('flights', []))}, "
                f"hotels={len(parsed_data.get('hotels', []))}, restaurants={len(parsed_data.get('restaurants', []))}, "
                f"days={len(parsed_data.get('day_by_day_plan', []))}"
            )
        except Exception as enrich_err:
            logger.error(f"Error enriching structured response with markdown parser: {enrich_err}")

        # Delete any existing output entries for this trip plan
        await delete_trip_plan_outputs(trip_plan_id=trip_plan_id)

        final_response = json.dumps(
            {
                "itinerary": json_response_output,
                "budget_agent_response": budget_text,
                "destination_agent_response": dest_text,
                "flight_agent_response": flight_text,
                "hotel_agent_response": hotel_text,
                "restaurant_agent_response": rest_text,
                "itinerary_agent_response": itin_text,
            },
            indent=2,
        )


        # Create new output entry
        await create_trip_plan_output(
            trip_plan_id=trip_plan_id,
            itinerary=final_response,
            summary="",
        )

        # Update status to completed
        await update_trip_plan_status(
            trip_plan_id=trip_plan_id,
            status="completed",
            current_step="Plan generated and saved",
            completed_at=datetime.now(timezone.utc),
        )

        return final_response
    except Exception as e:
        logger.error(
            f"Error generating travel plan for {trip_plan_id}: {str(e)}", exc_info=True
        )
        # Update status to failed
        await update_trip_plan_status(
            trip_plan_id=trip_plan_id,
            status="failed",
            error=str(e),
            completed_at=datetime.now(timezone.utc),
        )
        raise
