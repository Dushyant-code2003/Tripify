# Tripify — Agent Architecture

Tripify uses a multi-agent system powered by [Agno](https://github.com/agno-agi/agno) to generate personalized travel plans. This document reflects the actual implementation in `backend/agents/`, `backend/tools/`, and `backend/services/plan_service.py`.

## Orchestration Flow

While `backend/agents/team.py` also defines a coordinated Agno `Team` (`trip_planning_team`), the active pipeline executed by `POST /api/plan/trigger` in `backend/services/plan_service.py` runs **6 specialized agents sequentially** via `safe_agent_run` (with retries and short breathing delays between calls to handle API rate limits):

1. **Destination Explorer** (`agents/destination.py`)
   - Researches mainstream attractions, popular spots, districts, common activities, and general visitor tips.
   - Tools: Optional `ExaTools(num_results=10)` when `EXA_API_KEY` is configured.

2. **Flight Search Assistant** (`agents/flight.py`)
   - Searches flight options and summarizes pricing, schedules, durations, stops, and booking guidance.
   - Tools: `get_google_flights` (`tools/google_flight.py`), powered by `fast-flights` with city-to-IATA airport code resolution and date normalization.

3. **Hotel Search Assistant** (`agents/hotel.py`)
   - Recommends accommodations matched to destination, dates, guest count, rooms, and preferences.
   - Tools: `kayak_hotel_url_generator` (`tools/kayak_hotel.py`) and `scrape_website` (`tools/scrape.py`).
   - Note: `scrape_website` uses Firecrawl when `FIRECRAWL_API_KEY` is set and otherwise falls back to a basic HTTP `requests.get`, which typically cannot render dynamic JS listings on Kayak.

4. **Culinary Guide** (`agents/food.py`)
   - Recommends restaurants, food markets, local specialties, dietary notes, and dining tips.
   - Tools: Optional `ExaTools()` when `EXA_API_KEY` is configured.

5. **Itinerary Specialist** (`agents/itinerary.py`)
   - Receives the combined research from the previous four agents and builds a day-by-day schedule broken into morning, afternoon, and evening blocks.
   - Tools: Optional `ExaTools(num_results=8)` (`EXA_API_KEY`) and optional `FirecrawlTools(formats=["markdown"])` (`FIRECRAWL_API_KEY`).

6. **Budget Optimizer** (`agents/budget.py`)
   - Analyzes estimated trip costs against the user's budget and currency, suggesting cost-saving adjustments.
   - Tools: None (LLM reasoning only).

## Structured Output & Fallback Enrichment

After the 6 agents finish:
1. `agents/structured_output.py` (`convert_to_model`) prompts the configured LLM to convert the combined Markdown into the `TravelPlanTeamResponse` Pydantic schema (`models/travel_plan.py`).
2. `utils/parser_utils.py` (`build_fallback_itinerary`) parses Markdown tables and headings from the individual agent responses. Any section missing or empty in the LLM-generated JSON (such as `flights`, `hotels`, `day_by_day_plan`, `restaurants`, `attractions`, `tips`, `budget_insights`) is populated from this deterministic fallback parser.
3. Both the structured JSON (`itinerary`) and the raw per-agent Markdown responses are stored together in `trip_plan_output`.

## LLM Configuration

All agents share the model created in `config/llm.py`, selected via `LLM_PROVIDER`:
- `gemini` (Google Gemini)
- `openrouter` (OpenRouter)
- `openai` (OpenAI)
- `ollama` (local Ollama)
- `local` (local OpenAI-compatible endpoint such as LM Studio or vLLM)

## Unused / Legacy Modules

- `agents/team.py` — defines `trip_planning_team` (`mode="coordinate"` with `ReasoningTools`), imported in `plan_service.py` but not currently invoked during plan generation.
- `tools/kayak_flight.py` — defines `kayak_flight_url_generator`, currently commented out in `agents/flight.py`.
