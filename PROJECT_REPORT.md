# ✈️ Tripify — Project & System Report

## 1. Problem Statement
Planning a multi-day trip is fragmented across flight sites, hotel listings, restaurant guides, and spreadsheets. **Tripify** addresses this by running a sequential **multi-agent AI pipeline** that researches attractions, flights, accommodations, dining, daily pacing, and budget optimization from a single form submission.

---

## 2. Tech Stack & Infrastructure

- **Frontend:** Next.js `15.3.3` (React `19`, TypeScript, Tailwind CSS `4`, Radix UI, Lucide React, React Hook Form, Zod, `react-markdown`, `remark-gfm`, `remark-breaks`, `pnpm`)
- **Authentication:** Better Auth (email/password) protecting `/plan` via Next.js middleware
- **Backend:** FastAPI (Python `3.10+`, Agno `>=2.3.24`, Pydantic v2, async SQLAlchemy + `asyncpg`, Loguru)
- **Database & ORM:** PostgreSQL shared by Prisma ORM (frontend) and SQLAlchemy/`asyncpg` (backend)
- **LLM Engine (`backend/config/llm.py`):** Configurable via `LLM_PROVIDER` — supports Google Gemini, OpenRouter, OpenAI, Ollama, and local OpenAI-compatible endpoints
- **Flight Data:** `fast-flights` (Google Flights scraper) with city-to-IATA resolution and date normalization (`backend/tools/google_flight.py`)
- **Hotel & Web Tools:** Kayak search URL generator (`backend/tools/kayak_hotel.py`), `scrape_website` (optional Firecrawl API or HTTP fallback), and optional `ExaTools` / `FirecrawlTools` when API keys are supplied

---

## 3. Database Schema Overview
Defined in `client/prisma/schema.prisma`:
1. `User`, `Session`, `Account`, `Verification`, `Jwks` — Better Auth tables.
2. `TripPlan` — Stores traveler name, origin, destination, dates, duration, group details, budget/currency, style, vibes, priorities, pace, and notes.
3. `TripPlanStatus` — Tracks `status` (`pending`, `processing`, `completed`, `failed`), `currentStep`, `error`, and timestamps.
4. `TripPlanOutput` — Stores serialized JSON containing the structured `itinerary` plus raw per-agent Markdown responses.
5. `plan_tasks` — Background job queue table (`queued`, `in_progress`, `success`, `error`) managed by FastAPI.

---

## 4. Multi-Agent Workflow (`backend/services/plan_service.py`)
1. **Destination Explorer** — Researches popular attractions, neighborhoods, activities, and visitor tips.
2. **Flight Search Assistant** — Calls `get_google_flights` (`fast-flights`) and summarizes flight options.
3. **Hotel Search Assistant** — Generates Kayak URLs, attempts `scrape_website`, and recommends accommodations.
4. **Culinary Guide** — Recommends restaurants, food markets, and local specialties.
5. **Itinerary Specialist** — Produces a structured day-by-day morning/afternoon/evening schedule.
6. **Budget Optimizer** — Calculates estimated costs against the user's budget limit and suggests savings.
7. **Structured Formatter & Fallback Parser** — Runs `convert_to_model` (`agents/structured_output.py`) to produce `TravelPlanTeamResponse` JSON, then enriches any missing fields using `utils/parser_utils.py`.

---

## 5. Presentation Layer

- **Storytelling Mode (`client/components/story-telling-view.tsx`)** — Hero summary banner, sticky chapter navigation ribbon (*The Departure*, *Day-by-Day Chapters*, *Stays*, *Flavors*, *Landmarks*, etc.), Morning/Afternoon/Evening story cards, interactive completion checkboxes, and link sharing.
- **Classic Dashboard (`client/app/plan/[id]/page.tsx`)** — Tabbed view for Itinerary, Destination Guide, Hotels, Flights, Dining, and Budget, with Markdown fallback rendering when structured arrays are empty.

---

## 6. Local Runtime Endpoints
- **Frontend:** `http://localhost:3000`
- **Backend:** `http://127.0.0.1:8000` (health check: `/api/health`)
- **Database:** PostgreSQL configured via `DATABASE_URL` in both `client/.env.local` and `backend/.env`

---

## 7. Known Gaps & Deployment Notes
- `backend/Dockerfile` currently references older paths (`server:app`, `routers/`) rather than `api.app:app` and `router/`.
- `POST /api/plan/submit` stores `userId: null`, and `GET /api/plans` lists all stored plans without per-user filtering.
- Without `FIRECRAWL_API_KEY`, scraping JS-rendered Kayak pages falls back to basic HTTP requests, so hotel results rely on agent synthesis and generated Kayak links.
