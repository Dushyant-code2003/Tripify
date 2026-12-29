# Tripify — Frontend (`client/`)

Next.js 15 (App Router, React 19, TypeScript, Tailwind CSS v4) frontend for **Tripify**.

## Setup

1. **Install dependencies:**
   ```bash
   pnpm install
   ```

2. **Configure environment:**
   ```bash
   cp .env.example .env.local
   ```
   Update `.env.local` with:
   - `NEXT_PUBLIC_BASE_URL` (default `http://localhost:3000`)
   - `BACKEND_API_URL` (default `http://localhost:8000`)
   - `DATABASE_URL` (PostgreSQL connection string shared with `backend/.env`)
   - `BETTER_AUTH_SECRET` (random 32+ character secret)

3. **Setup database:**
   ```bash
   pnpm prisma generate
   pnpm prisma db push
   ```

4. **Run the development server:**
   ```bash
   pnpm dev
   ```
   Open [http://localhost:3000](http://localhost:3000).

> Note: Typography uses [`DM_Sans`](https://fonts.google.com/specimen/DM+Sans) loaded via `next/font/google` in `app/layout.tsx`.

## Full Documentation

See the root [`README.md`](../README.md) for the complete architecture, backend setup, API endpoints, and deployment checklist.
