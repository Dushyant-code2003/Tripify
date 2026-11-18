import asyncio
import httpx
import json
import time
import sys

def log(msg):
    print(msg, flush=True)

async def test_full_pipeline():
    log("=" * 80)
    log("STARTING FULL END-TO-END SYSTEM TEST")
    log("=" * 80)

    payload = {
        "name": "Dushyant Patidar",
        "destination": "Goa",
        "startingLocation": "Delhi",
        "travelDates": {
            "start": "2026-10-10T00:00:00.000Z",
            "end": "2026-10-13T00:00:00.000Z"
        },
        "dateInputType": "picker",
        "duration": 3,
        "travelingWith": "Friends",
        "adults": 2,
        "children": 0,
        "ageGroups": ["18-25"],
        "budget": 25000,
        "budgetCurrency": "INR",
        "travelStyle": "backpacker",
        "budgetFlexible": True,
        "vibes": ["adventure", "food-focused", "relaxing"],
        "priorities": ["Beaches", "Local seafood", "Water sports"],
        "interests": "Sightseeing, beach parties, scootering around Goa",
        "rooms": 1,
        "pace": [3],
        "beenThereBefore": "no",
        "lovedPlaces": "Anjuna, Palolem",
        "additionalInfo": "Looking for budget beachfront stays and great food."
    }

    async with httpx.AsyncClient(timeout=180.0) as client:
        log("\n[Step 1] Submitting trip plan to Next.js API (POST http://localhost:3000/api/plan/submit)...")
        res = await client.post("http://localhost:3000/api/plan/submit", json=payload)
        log(f"Submit Response Status: {res.status_code}")
        submit_data = res.json()
        log("Submit Response Body:\n" + json.dumps(submit_data, indent=2))

        trip_id = submit_data.get("tripPlanId")
        if not trip_id:
            log("ERROR: No tripPlanId returned!")
            return

        log(f"\n[Step 2] Polling status for tripPlanId: {trip_id}...")
        start_time = time.time()
        last_step = ""

        while True:
            await asyncio.sleep(3)
            try:
                status_res = await client.get(f"http://localhost:3000/api/plans/{trip_id}")
                if status_res.status_code != 200:
                    log(f"Error fetching status: {status_res.status_code} - {status_res.text}")
                    continue

                status_json = status_res.json()
                trip_plan_obj = status_json.get("tripPlan", {})
                plan_status = trip_plan_obj.get("status") or {}
                current_status = plan_status.get("status")
                current_step = plan_status.get("currentStep", "")

                if current_step != last_step or current_status != "processing":
                    elapsed = int(time.time() - start_time)
                    log(f"[{elapsed}s] Status: '{current_status}' | Current Step: '{current_step}'")
                    last_step = current_step

                if current_status == "completed":
                    log(f"\n Plan generation completed successfully in {int(time.time() - start_time)} seconds!")
                    
                    output = trip_plan_obj.get("output") or {}
                    itinerary_raw = output.get("itinerary", "")
                    
                    log("\n" + "=" * 80)
                    log("FULL MULTI-AGENT REPORT VERIFICATION")
                    log("=" * 80)
                    
                    try:
                        parsed_output = json.loads(itinerary_raw)
                        for key in [
                            "destination_agent_response",
                            "flight_agent_response",
                            "hotel_agent_response",
                            "restaurant_agent_response",
                            "itinerary_agent_response",
                            "budget_agent_response"
                        ]:
                            val = parsed_output.get(key, "")
                            log(f"\n>>> {key.upper()}:")
                            log("-" * 60)
                            log(val[:1000] if val else "(EMPTY)")
                        
                        log("\n>>> STRUCTURED ITINERARY PREVIEW:")
                        log("-" * 60)
                        struct_itin = parsed_output.get("itinerary", "")
                        log(str(struct_itin)[:1000])
                        
                    except Exception as e:
                        log("Raw Output: " + itinerary_raw[:1500])
                    break

                elif current_status == "failed":
                    log(f"\n❌ Plan generation failed: {plan_status.get('error')}")
                    break
            except Exception as ex:
                log(f"Polling loop exception: {ex}")

if __name__ == "__main__":
    asyncio.run(test_full_pipeline())
