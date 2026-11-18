import asyncio
import json
from loguru import logger
from services.db_service import initialize_db_pool, close_db_pool
from repository.trip_plan_repository import get_trip_plan_output, get_trip_plan_status
from services.plan_service import generate_travel_plan
from models.travel_plan import TravelPlanAgentRequest, TravelPlanRequest, TravelDates

async def main():
    logger.info("Initializing DB pool...")
    await initialize_db_pool()

    test_request = TravelPlanAgentRequest(
        trip_plan_id="test-e2e-trip-001",
        travel_plan=TravelPlanRequest(
            name="Dushyant Patidar",
            destination="Goa",
            starting_location="Delhi",
            duration=3,
            date_input_type="picker",
            travel_dates=TravelDates(start="2026-10-10T00:00:00.000Z", end="2026-10-13T00:00:00.000Z"),
            adults=2,
            children=0,
            traveling_with="Friends",
            age_groups=["18-25"],
            rooms=1,
            budget=25000,
            budget_currency="INR",
            budget_flexible=True,
            travel_style="backpacker",
            pace=[3],
            vibes=["adventure", "food-focused", "relaxing"],
            priorities=["Beaches", "Local seafood", "Water sports"],
            interests="Sightseeing, beach parties, scootering around Goa",
            been_there_before="no",
            loved_places="Anjuna, Palolem",
            additional_info="Looking for budget beachfront stays and great food."
        )
    )

    logger.info("Starting test generation with Multi-Agent team...")
    result = await generate_travel_plan(test_request)
    logger.info(f"generate_travel_plan finished. Result length: {len(result) if result else 0}")

    output_entry = await get_trip_plan_output("test-e2e-trip-001")
    if output_entry:
        logger.info("Successfully retrieved output entry from PostgreSQL!")
        parsed_out = json.loads(output_entry.itinerary)
        print("\n" + "="*80)
        print("AGENT OUTPUT KEYS:", list(parsed_out.keys()))
        print("="*80)
        print("\n--- DESTINATION RESEARCH (Snippet) ---")
        print(parsed_out.get("destination_agent_response", "")[:600])
        print("\n--- FLIGHT RESEARCH (Snippet) ---")
        print(parsed_out.get("flight_agent_response", "")[:600])
        print("\n--- HOTEL RESEARCH (Snippet) ---")
        print(parsed_out.get("hotel_agent_response", "")[:600])
        print("\n--- RESTAURANT RESEARCH (Snippet) ---")
        print(parsed_out.get("restaurant_agent_response", "")[:600])
        print("\n--- ITINERARY (Snippet) ---")
        print(parsed_out.get("itinerary_agent_response", "")[:600])
        print("\n--- BUDGET (Snippet) ---")
        print(parsed_out.get("budget_agent_response", "")[:600])
        print("\n--- STRUCTURED ITINERARY JSON (Snippet) ---")
        print(parsed_out.get("itinerary", "")[:1000])
        print("="*80 + "\n")
    else:
        logger.error("No output entry found in database!")

    await close_db_pool()

if __name__ == "__main__":
    asyncio.run(main())
