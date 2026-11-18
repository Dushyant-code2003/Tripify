# ✈️ Tripify AI (Tripify) - Complete Project & System Report

## 1. Problem Statement
Planning a modern multi-destination trip is time-consuming and fragmented. Travelers must manually compare airline prices, research local hotels, find authentic food spots, sequence activities geographically, and track their budget across multiple apps.

**Tripify AI** solves this problem by using an autonomous **Multi-Agent AI Architecture** where 6 specialized AI agents collaborate sequentially to research, price, schedule, and optimize a personalized travel plan in under a minute.

---

## 2. Tech Stack & Infrastructure

- **Frontend Framework:** Next.js 15 (React 19, TypeScript, Tailwind CSS, Lucide icons, Framer Motion)
- **Backend Orchestrator:** FastAPI (Python 3.10+, Agno Multi-Agent Framework, Pydantic v2)
- **Database & ORM:** PostgreSQL (Tripify database on localhost:5432), Prisma ORM
- **LLM Engine:** Google Gemini (gemini-3.5-flash-lite primary, gemini-3.7-flash fallback)
- **Flight Data API:** fast-flights (Google Flights scraper)
- **Hotel & Web Tools:** Kayak URL generator, location matching algorithms

---

## 3. Database Schema Overview
The database operates on PostgreSQL with the following core entities:
1. User, Account, Session: User authentication and authorization.
2. TripPlan: Master record storing travel dates, group size, origin, destination, budget, preferences, and serialized output.
3. TripPlanStatus: Real-time tracking of generation status (pending, processing, completed, failed) and the current step label.
4. TripPlanOutput: Stored structured itinerary JSON and rendered markdown content.
5. PlanTasks: Task queue monitoring for asynchronous agent background jobs.

---

## 4. Multi-Agent Workflow
1. Destination Agent: Researches top attractions, cultural sights, timing, and entry fees.
2. Flight Search Assistant: Fetches live airfare and flight duration with Google Flights.
3. Hotel Search Assistant: Scrapes neighborhood hotel listings and nightly price ranges.
4. Culinary Guide: Identifies top regional restaurants and food experiences.
5. Itinerary Specialist: Builds balanced morning, afternoon, and evening daily schedules.
6. Budget Optimizer: Calculates total estimated expenditure against user budget limit.
7. Structured Formatter: Serializes all agent outputs into validated JSON and Markdown tabs.

---

## 5. How to Run & Verify

1. Backend: running on http://127.0.0.1:8000
2. Frontend: running on http://localhost:3000
3. PostgreSQL: running on localhost:5432


---

## 7. Storytelling UI & Presentation Layer

A dedicated **Storytelling Mode** (StoryTellingView) was created to elevate travel plans into an engaging, responsive narrative:
- **Story Hero Banner:** Vibrant gradient hero with destination headline, origin-destination vector, travel party badges, target budget, and instant share action.
- **Sticky Chapter Navigation Ribbon:** Quick jumps across *The Departure (Flights)*, *Day-by-Day Story Chapters*, *Stays (Hotels)*, *Flavors (Dining)*, *Landmarks (Attractions)*, *Budget & Travel Wisdom*, and *Full Chronicle*.
- **Time-of-Day Ambient Story Cards:** Morning Awakening (sunrise gradient), Midday Expeditions (sunburst), and Twilight Feasts (sunset gradient) with interactive 'Mark as Explored' checkboxes.
- **Dual Presentation Modes:** Seamless toggle between **📖 Storytelling Mode** (cinematic visual flow) and **📊 Classic Dashboard** (tabbed data grid).
- **Attribution Cleanup:** Removed external author mentions throughout project footer and docs.
