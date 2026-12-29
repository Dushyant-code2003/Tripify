# ✈️ Tripify

**AI-powered travel planning and visual itinerary chronicles.**

Tripify is a full-stack multi-agent travel planning web application. Describe your destination, dates, group size, budget, and travel preferences through a multi-step form—six specialized AI agents run sequentially in the backend to research attractions, flights, hotels, dining, a day-by-day schedule, and budget optimization, then present the result in both an interactive **Storytelling Mode** and a tabbed **Classic Dashboard**.

> **Built by:** [Dushyant Patidar](https://github.com/Dushyant-code2003)  
> **Live App:** [tripify-chi.vercel.app](https://tripify-chi.vercel.app)  
> **Backend API Health:** [tripify-backend-zdae.onrender.com/api/health](https://tripify-backend-zdae.onrender.com/api/health)

---

## ✨ Features

- **Multi-Step Trip Builder (`/plan`)** — Guided form covering destination, origin, travel dates (picker or flexible text), party size, budget/currency, travel style, vibes, priorities, pace, rooms, and personal notes.
- **6-Agent Sequential Research Pipeline** — Dedicated Agno agents generate destination guidance, flights, hotels, dining, a day-by-day itinerary, and budget optimization, tracked live via database status updates.
- **Dual Presentation Modes (`/plan/[id]`)**
  - **Storytelling Mode (`StoryTellingView`)** — Hero summary, sticky chapter navigation ribbon, Morning/Afternoon/Evening story cards, interactive completion checkboxes, and link sharing.
  - **Classic Dashboard** — Tabbed view for Itinerary, Destination Guide, Hotels, Flights, Dining, and Budget with Markdown fallback whenever structured fields are empty.
- **Structured Output with Deterministic Fallback** — Converts combined agent output into the `TravelPlanTeamResponse` Pydantic schema via an LLM pass, then enriches any missing sections using a deterministic Markdown parser (`backend/utils/parser_utils.py`).
- **Anthology / Saved Plans (`/plans`)** — View saved trip plans, monitor generation status (`pending`, `processing`, `completed`, `failed`), retry failed generations, or delete plans.
- **Authentication (`/auth`)** — Email/password authentication powered by Better Auth + Prisma (middleware protects `/plan`).
- **Multi-Provider LLM Support** — Switch providers via `LLM_PROVIDER` in `backend/.env`: Google Gemini, OpenRouter, OpenAI, Ollama, or any local OpenAI-compatible server (LM Studio, vLLM).

---

## ⚙️ How It Works

1. **Submit Trip Request** — The Next.js frontend validates the form, saves a `TripPlan` row in PostgreSQL via Prisma (`POST /api/plan/submit`), and triggers the FastAPI backend (`POST /api/plan/trigger`).
2. **Background Task Tracking** — FastAPI records a job in `plan_tasks` and updates `trip_plan_status` (`currentStep` and `status`) as each stage runs asynchronously.
3. **Sequential Multi-Agent Pipeline** — `backend/services/plan_service.py` runs 6 Agno agents in order:
   1. **Destination Explorer** — Researches popular attractions, activities, areas, and visitor tips.
   2. **Flight Search Assistant** — Queries Google Flights via `fast-flights` (with city-to-IATA resolution and date normalization) and summarizes flight options.
   3. **Hotel Search Assistant** — Builds Kayak hotel search URLs (`kayak_hotel_url_generator`), attempts scraping via `scrape_website` (optional Firecrawl API or HTTP fallback), and recommends stays matching budget and preferences.
   4. **Culinary Guide** — Recommends restaurants, food markets, local specialties, and dining tips.
   5. **Itinerary Specialist** — Combines the prior outputs into a morning/afternoon/evening schedule.
   6. **Budget Optimizer** — Breaks down estimated costs and suggests budget adjustments.
4. **Structured Serialization & Fallback Parsing** — `convert_to_model` attempts to extract JSON matching `TravelPlanTeamResponse`; if any array is empty or JSON conversion fails, `utils/parser_utils.py` parses Markdown tables/headings from the raw agent responses so cards and tabs still render.
5. **Storage & Polling** — Final JSON (structured `itinerary` plus raw per-agent Markdown responses) is stored in `trip_plan_output`. The `/plan/[id]` page renders progress and switches to the completed itinerary automatically.

> **Note:** `backend/agents/team.py` also defines a coordinated Agno `Team` (`trip_planning_team`), though the active generation pipeline in `services/plan_service.py` executes the 6 agents sequentially with retry handling and rate-limit breathing delays.

---

## 🛠️ Tech Stack

### Frontend (`client/`)
- **Framework:** Next.js `15.3.9` (App Router, Turbopack), React `19`, TypeScript `5`
- **Styling & UI:** Tailwind CSS `4`, Radix UI primitives, Lucide React icons, `DM_Sans` (`next/font/google`), `sonner` toasts
- **Forms & Validation:** React Hook Form, Zod, `react-day-picker`, `date-fns`
- **Rendering:** `react-markdown`, `remark-gfm`, `remark-breaks`
- **Auth & ORM:** Better Auth (email/password), Prisma ORM `6.8.2`
- **Package Manager:** `pnpm`

### Backend (`backend/`)
- **Framework:** Python `3.10+`, FastAPI, Uvicorn, Pydantic v2
- **AI Orchestration:** Agno (`>=2.3.24`)
- **Database:** PostgreSQL via async SQLAlchemy + `asyncpg` (and `psycopg2-binary` for migrations/sync drivers)
- **Logging:** Loguru

### LLM & Tool Integrations
- **LLM Providers (`backend/config/llm.py`):**
  - `gemini` — Google Gemini (`google-genai`)
  - `openrouter` — OpenRouter
  - `openai` — OpenAI
  - `ollama` — Local Ollama
  - `local` — Local OpenAI-compatible endpoints (LM Studio, vLLM)
- **Flights:** `fast-flights` (Google Flights scraper) with built-in city-to-IATA lookup and date normalization (`backend/tools/google_flight.py`)
- **Hotels & Scraping:** Kayak search URL generator (`backend/tools/kayak_hotel.py`) + `scrape_website` (`backend/tools/scrape.py`, uses Firecrawl when `FIRECRAWL_API_KEY` is set or falls back to `requests`)
- **Optional Web Research:** `ExaTools` (enabled on Destination, Dining, and Itinerary agents only when `EXA_API_KEY` is set) and `FirecrawlTools` (enabled on Itinerary agent only when `FIRECRAWL_API_KEY` is set)

> **Important:** Live flight data depends on `fast-flights` / Google Flights availability for the requested route and date window. Without `FIRECRAWL_API_KEY`, Kayak's JS-rendered pages do not return full scraped listings via plain HTTP, so hotel recommendations rely on the agent's synthesis plus generated Kayak booking links.

---

## 📁 Project Structure

```text
Tripify/
├── client/                         # Next.js 15 frontend
│   ├── app/
│   │   ├── page.tsx                # Landing page
│   │   ├── auth/page.tsx           # Sign in / Sign up (Better Auth)
│   │   ├── plan/page.tsx           # Multi-step trip builder (protected by middleware)
│   │   ├── plan/[id]/page.tsx      # Trip details (Storytelling Mode & Classic Dashboard)
│   │   ├── plans/page.tsx          # Saved plans list (Anthology)
│   │   ├── icon.svg / icon.tsx     # App tab icons
│   │   └── api/                    # Auth, plan submit, list, get/delete, retry routes
│   ├── components/
│   │   ├── header.tsx / footer.tsx
│   │   ├── story-telling-view.tsx  # Interactive Storytelling Mode component
│   │   └── ui/                     # Reusable Radix-based UI components
│   ├── lib/                        # Auth client/server, Prisma client, utils
│   ├── prisma/                     # Prisma schema & migrations
│   └── middleware.ts               # Redirects unauthenticated /plan visits to /auth
├── backend/                        # FastAPI + Agno multi-agent backend
│   ├── main.py                     # Uvicorn entrypoint (port 8000)
│   ├── api/app.py                  # FastAPI app, CORS, health check, DB pool lifespan
│   ├── router/plan.py              # POST /api/plan/trigger
│   ├── services/
│   │   ├── plan_service.py         # Sequential 6-agent pipeline + enrichment
│   │   └── db_service.py           # Async PostgreSQL connection pool
│   ├── agents/                     # Destination, Flight, Hotel, Food, Itinerary, Budget, Team, Structured Output
│   ├── tools/                      # google_flight, kayak_hotel, kayak_flight (unused), scrape
│   ├── utils/parser_utils.py       # Deterministic Markdown-to-JSON fallback parser
│   ├── models/                     # Pydantic & SQLAlchemy models
│   ├── repository/                 # DB repositories for trip plans and plan_tasks
│   ├── migrations/                 # SQL migration scripts
│   └── config/                     # LLM provider config & Loguru setup
└── PROJECT_REPORT.md               # Concise technical system report
```

---

## 🔌 API Endpoints

### Backend (FastAPI — default `http://localhost:8000`)
| Method | Endpoint | Description |
|--------|----------|-------------|
| `GET` | `/api/health` | Health check with UTC timestamp |
| `POST` | `/api/plan/trigger` | Queues a background `plan_tasks` job and runs the 6-agent pipeline |

### Frontend (Next.js — default `http://localhost:3000`)
| Method | Endpoint | Description |
|--------|----------|-------------|
| `GET/POST` | `/api/auth/[...all]` | Better Auth handlers |
| `POST` | `/api/plan/submit` | Saves a `TripPlan` in PostgreSQL and calls backend `/api/plan/trigger` |
| `GET` | `/api/plans` | Lists saved trip plans (most recent first) |
| `GET/DELETE` | `/api/plans/[id]` | Fetches a trip plan (with `status` and `output`) or deletes it |
| `POST` | `/api/plans/[id]/retry` | Retries generation for an existing trip plan |

---

## 🚀 Local Setup

### Prerequisites
- **Node.js** `20+` and **`pnpm`** (`9.x`)
- **Python** `3.10+`
- **PostgreSQL** database (local or hosted, e.g. Neon)
- An API key for at least one LLM provider (`GEMINI_API_KEY`, `OPENROUTER_API_KEY`, `OPENAI_API_KEY`), or a local Ollama / OpenAI-compatible server

### 1. Clone the repository
```bash
git clone https://github.com/Dushyant-code2003/Tripify.git
cd Tripify
```

### 2. Configure & start the Backend (`backend/`)
```bash
cd backend
python -m venv .venv
# Windows:
.venv\Scripts\activate
# macOS/Linux:
# source .venv/bin/activate

pip install -r requirements.txt
cp .env.example .env
```

Edit `backend/.env` with your PostgreSQL `DATABASE_URL` and chosen `LLM_PROVIDER` (plus optional `EXA_API_KEY` / `FIRECRAWL_API_KEY`).

Run the server:
```bash
uvicorn api.app:app --host 127.0.0.1 --port 8000 --reload
```

### 3. Configure & start the Frontend (`client/`)
```bash
cd ../client
pnpm install
cp .env.example .env.local
```

Edit `client/.env.local`:
```env
NEXT_PUBLIC_BASE_URL=http://localhost:3000
BACKEND_API_URL=http://localhost:8000
DATABASE_URL=postgresql://postgres:postgres@localhost:5432/Tripify
BETTER_AUTH_SECRET=replace_with_a_random_32_plus_char_secret
```

Generate Prisma client and push schema to PostgreSQL:
```bash
pnpm prisma generate
pnpm prisma db push
```

Start the dev server:
```bash
pnpm dev
```

Open `http://localhost:3000`.

> **Note:** Both `client/` and `backend/` point to the same PostgreSQL database. Run `pnpm prisma db push` (which creates all tables including `plan_tasks`) before triggering plan generation.

---

## 🌐 Deployment Checklist

To deploy Tripify live:
1. **Database:** Provision a hosted PostgreSQL database (e.g., [Neon](https://neon.tech/) or Supabase) and push the schema with `pnpm prisma db push`.
2. **Backend:** Deploy `backend/` to [Render](https://render.com/) (a [`render.yaml`](./render.yaml) Blueprint is included), Railway, or any Docker host using `backend/Dockerfile`:
   ```bash
   uvicorn api.app:app --host 0.0.0.0 --port $PORT
   ```
   Set `DATABASE_URL`, `LLM_PROVIDER`, your LLM API key/model ID, and optional `EXA_API_KEY` / `FIRECRAWL_API_KEY`.
3. **Frontend:** Deploy `client/` to [Vercel](https://vercel.com/) with root directory `client` and set:
   - `NEXT_PUBLIC_BASE_URL` → your deployed frontend URL
   - `BACKEND_API_URL` → your deployed backend URL
   - `DATABASE_URL` → the same PostgreSQL connection string
   - `BETTER_AUTH_SECRET` → a strong random secret
