"use client";

import React, { useState } from "react";
import { Badge } from "@/components/ui/badge";
import { Card, CardContent, CardHeader, CardTitle, CardDescription } from "@/components/ui/card";
import { Button } from "@/components/ui/button";
import { Separator } from "@/components/ui/separator";
import {
  CalendarDays,
  Compass,
  DollarSign,
  Globe,
  Home,
  Landmark,
  Lightbulb,
  MapPin,
  Plane,
  Receipt,
  Share2,
  Sparkles,
  Star,
  Sun,
  Sunrise,
  Sunset,
  Utensils,
  CheckCircle2,
  ChevronRight,
  TrendingDown,
  Luggage,
} from "lucide-react";
import ReactMarkdown from "react-markdown";
import remarkGfm from "remark-gfm";
import remarkBreaks from "remark-breaks";
import { sanitizeAgentMarkdown, formatDayDate } from "@/lib/format-travel";

interface DayPlan {
  day: number;
  date: string;
  morning: string;
  afternoon: string;
  evening: string;
  notes?: string;
}

interface Hotel {
  hotel_name: string;
  price: string;
  rating: string;
  address: string;
  amenities: string[];
  description?: string;
  url?: string;
}

interface Attraction {
  name: string;
  description?: string;
}

interface Flight {
  duration: string;
  price: string;
  departure_time: string;
  arrival_time: string;
  airline: string;
  flight_number?: string;
  url?: string;
  stops?: number;
}

interface Restaurant {
  name: string;
  description?: string;
  location?: string;
  url?: string;
}

interface Itinerary {
  day_by_day_plan: DayPlan[];
  hotels: Hotel[];
  attractions: Attraction[];
  flights: Flight[];
  restaurants?: Restaurant[];
  tips?: string[];
  budget_insights?: string[];
}

export interface StoryTripProps {
  id: string;
  name?: string;
  destination?: string;
  startingLocation?: string;
  travelDatesStart?: string;
  travelDatesEnd?: string;
  duration?: number;
  travelingWith?: string;
  adults?: number;
  children?: number;
  ageGroups?: string[];
  budget?: number;
  budgetCurrency?: string;
  travelStyle?: string;
  budgetFlexible?: boolean;
  vibes?: string[];
  priorities?: string[];
  interests?: string;
  rooms?: number;
  pace?: number[];
  beenThereBefore?: string;
  lovedPlaces?: string;
  additionalInfo?: string;
  itinerary?: Itinerary;
  budget_agent_response?: string;
  destination_agent_response?: string;
  flight_agent_response?: string;
  hotel_agent_response?: string;
  restaurant_agent_response?: string;
  itinerary_agent_response?: string;
}

export default function StoryTellingView({ trip }: { trip: StoryTripProps }) {
  const days = trip.itinerary?.day_by_day_plan || [];
  const flights = (trip.itinerary?.flights || []).filter(
    (f) => f.airline !== "TBD" && f.departure_time !== "TBD"
  );
  const hotels = trip.itinerary?.hotels || [];
  const restaurants = trip.itinerary?.restaurants || [];
  const attractions = trip.itinerary?.attractions || [];
  const tips = trip.itinerary?.tips || [];
  const budgetInsights = trip.itinerary?.budget_insights || [];

  const [activeChapter, setActiveChapter] = useState<string>(days.length > 0 ? "day-1" : "all");
  const [completedItems, setCompletedItems] = useState<Record<string, boolean>>({});
  const [copiedLink, setCopiedLink] = useState(false);

  const toggleItemCompleted = (key: string) => {
    setCompletedItems((prev) => ({ ...prev, [key]: !prev[key] }));
  };

  const handleShare = () => {
    if (typeof window !== "undefined") {
      navigator.clipboard.writeText(window.location.href);
      setCopiedLink(true);
      setTimeout(() => setCopiedLink(false), 2500);
    }
  };

  const formatCurrency = (amount?: number, currency?: string) => {
    if (!amount) return "Flexible";
    const symbols: Record<string, string> = {
      USD: "$",
      EUR: "€",
      GBP: "£",
      INR: "₹",
      JPY: "¥",
    };
    return `${symbols[currency || "USD"] || "$"}${amount.toLocaleString()}`;
  };

  return (
    <div className="w-full space-y-10 text-foreground animate-in fade-in duration-500">
      {/* 🌟 IMMERSIVE STORY HERO HEADER */}
      <div className="relative overflow-hidden rounded-3xl bg-gradient-to-br from-primary via-primary/85 to-accent text-primary-foreground p-6 sm:p-10 md:p-12 shadow-2xl border border-white/15">
        <div className="absolute -right-16 -top-16 w-80 h-80 bg-white/10 rounded-full blur-3xl pointer-events-none" />
        <div className="absolute -left-20 -bottom-20 w-72 h-72 bg-black/20 rounded-full blur-2xl pointer-events-none" />

        <div className="relative z-10 flex flex-col md:flex-row md:items-end md:justify-between gap-6">
          <div className="space-y-3 max-w-3xl">
            <div className="flex flex-wrap items-center gap-2">
              <span className="inline-flex items-center gap-1.5 px-3 py-1 rounded-full text-xs font-semibold bg-white/20 backdrop-blur-md text-white border border-white/20 uppercase tracking-wider">
                <Sparkles className="w-3.5 h-3.5 text-yellow-300" /> A Tripify Interactive Special Feature
              </span>
              <span className="inline-flex items-center gap-1 px-3 py-1 rounded-full text-xs font-medium bg-black/25 backdrop-blur-md text-white/90 border border-white/10">
                <Compass className="w-3.5 h-3.5" /> {trip.travelStyle || "Bespoke Experience"}
              </span>
              {trip.vibes && trip.vibes.length > 0 && (
                <span className="inline-flex items-center gap-1 px-3 py-1 rounded-full text-xs font-medium bg-white/15 backdrop-blur-md text-white">
                  ✨ {trip.vibes.slice(0, 2).join(" • ")}
                </span>
              )}
            </div>

            <h1 className="text-3xl sm:text-4xl md:text-5xl lg:text-6xl font-extrabold tracking-tight text-white drop-shadow-sm font-serif">
              The Chronicle of {trip.destination || "Your Adventure"}
            </h1>

            <p className="text-base sm:text-lg text-white/90 font-light leading-relaxed max-w-2xl">
              An unforgettable visual odyssey authored for <strong className="font-semibold text-white">{trip.name || "Explorers"}</strong> from{" "}
              <span className="underline decoration-white/40 underline-offset-4 font-medium">{trip.startingLocation || "Origin"}</span> to the scenic wonder of{" "}
              <span className="underline decoration-yellow-300 underline-offset-4 font-bold text-yellow-200">{trip.destination}</span>.
            </p>
          </div>

          <div className="flex flex-row md:flex-col items-center md:items-end gap-3">
            <div className="bg-black/30 backdrop-blur-xl border border-white/20 rounded-2xl p-4 sm:p-5 flex md:flex-col gap-4 text-left md:text-right shadow-lg">
              <div>
                <p className="text-xs text-white/70 uppercase tracking-wider font-semibold">Duration</p>
                <p className="text-xl font-bold text-white">{days.length || trip.duration || 3} Epic Days</p>
              </div>
              <Separator className="hidden md:block bg-white/20" />
              <div>
                <p className="text-xs text-white/70 uppercase tracking-wider font-semibold">Target Budget</p>
                <p className="text-xl font-bold text-yellow-300">{formatCurrency(trip.budget, trip.budgetCurrency)} <span className="text-xs text-white/80 font-normal">/ person</span></p>
              </div>
            </div>

            <Button
              onClick={handleShare}
              variant="outline"
              size="sm"
              className="bg-white/15 hover:bg-white/25 text-white border-white/30 backdrop-blur-md transition-all shadow-md"
            >
              <Share2 className="w-4 h-4 mr-2" />
              {copiedLink ? "Link Copied!" : "Share Journey"}
            </Button>
          </div>
        </div>

        {/* Story Stats Strip */}
        <div className="relative z-10 mt-8 pt-6 border-t border-white/15 grid grid-cols-2 sm:grid-cols-4 gap-4 text-white/90">
          <div className="flex items-center gap-3">
            <div className="p-2.5 rounded-xl bg-white/15 backdrop-blur-md">
              <Luggage className="w-5 h-5 text-yellow-300" />
            </div>
            <div>
              <p className="text-xs text-white/70">Party Size</p>
              <p className="text-sm font-semibold text-white">{trip.adults || 1} Adults {trip.travelingWith ? `(${trip.travelingWith})` : ""}</p>
            </div>
          </div>

          <div className="flex items-center gap-3">
            <div className="p-2.5 rounded-xl bg-white/15 backdrop-blur-md">
              <Plane className="w-5 h-5 text-sky-300" />
            </div>
            <div>
              <p className="text-xs text-white/70">Air Transit</p>
              <p className="text-sm font-semibold text-white">{flights.length > 0 ? `${flights[0].airline}` : (trip.flight_agent_response ? "Verified Airlines" : "Direct & Scenic")}</p>
            </div>
          </div>

          <div className="flex items-center gap-3">
            <div className="p-2.5 rounded-xl bg-white/15 backdrop-blur-md">
              <Home className="w-5 h-5 text-emerald-300" />
            </div>
            <div>
              <p className="text-xs text-white/70">Stays</p>
              <p className="text-sm font-semibold text-white">{hotels.length > 0 ? hotels.length : (trip.hotel_agent_response ? "5" : "Curated")} Curated Havens</p>
            </div>
          </div>

          <div className="flex items-center gap-3">
            <div className="p-2.5 rounded-xl bg-white/15 backdrop-blur-md">
              <Utensils className="w-5 h-5 text-rose-300" />
            </div>
            <div>
              <p className="text-xs text-white/70">Cuisine</p>
              <p className="text-sm font-semibold text-white">{restaurants.length > 0 ? restaurants.length : (trip.restaurant_agent_response ? "Curated" : "Local")} Local Feasts</p>
            </div>
          </div>
        </div>
      </div>

      {/* 🧭 CHAPTER NAVIGATION RIBBON */}
      <div className="sticky top-16 z-30 bg-background/95 backdrop-blur-xl border border-border/80 rounded-2xl p-2 shadow-md">
        <div className="flex items-center gap-1.5 overflow-x-auto pb-1 sm:pb-0 scrollbar-none">
          <span className="text-xs font-bold text-muted-foreground uppercase tracking-widest px-3 hidden lg:inline-block">
            Chapters:
          </span>

          {(flights.length > 0 || trip.flight_agent_response) && (
            <Button
              size="sm"
              variant={activeChapter === "flights" ? "default" : "ghost"}
              onClick={() => setActiveChapter("flights")}
              className={`rounded-xl text-xs font-semibold shrink-0 transition-all ${
                activeChapter === "flights" ? "shadow-sm" : "text-muted-foreground hover:text-foreground"
              }`}
            >
              <Plane className="w-3.5 h-3.5 mr-1.5" /> The Departure
            </Button>
          )}

          {days.map((d) => (
            <Button
              key={d.day}
              size="sm"
              variant={activeChapter === `day-${d.day}` ? "default" : "ghost"}
              onClick={() => setActiveChapter(`day-${d.day}`)}
              className={`rounded-xl text-xs font-semibold shrink-0 transition-all ${
                activeChapter === `day-${d.day}` ? "shadow-sm" : "text-muted-foreground hover:text-foreground"
              }`}
            >
              <CalendarDays className="w-3.5 h-3.5 mr-1.5" /> Day {d.day}
            </Button>
          ))}

          {(hotels.length > 0 || trip.hotel_agent_response) && (
            <Button
              size="sm"
              variant={activeChapter === "hotels" ? "default" : "ghost"}
              onClick={() => setActiveChapter("hotels")}
              className={`rounded-xl text-xs font-semibold shrink-0 transition-all ${
                activeChapter === "hotels" ? "shadow-sm" : "text-muted-foreground hover:text-foreground"
              }`}
            >
              <Home className="w-3.5 h-3.5 mr-1.5" /> Stays
            </Button>
          )}

          {restaurants.length > 0 && (
            <Button
              size="sm"
              variant={activeChapter === "dining" ? "default" : "ghost"}
              onClick={() => setActiveChapter("dining")}
              className={`rounded-xl text-xs font-semibold shrink-0 transition-all ${
                activeChapter === "dining" ? "shadow-sm" : "text-muted-foreground hover:text-foreground"
              }`}
            >
              <Utensils className="w-3.5 h-3.5 mr-1.5" /> Flavors
            </Button>
          )}

          {attractions.length > 0 && (
            <Button
              size="sm"
              variant={activeChapter === "attractions" ? "default" : "ghost"}
              onClick={() => setActiveChapter("attractions")}
              className={`rounded-xl text-xs font-semibold shrink-0 transition-all ${
                activeChapter === "attractions" ? "shadow-sm" : "text-muted-foreground hover:text-foreground"
              }`}
            >
              <Landmark className="w-3.5 h-3.5 mr-1.5" /> Landmarks
            </Button>
          )}

          <Button
            size="sm"
            variant={activeChapter === "budget" ? "default" : "ghost"}
            onClick={() => setActiveChapter("budget")}
            className={`rounded-xl text-xs font-semibold shrink-0 transition-all ${
              activeChapter === "budget" ? "shadow-sm" : "text-muted-foreground hover:text-foreground"
            }`}
          >
            <Receipt className="w-3.5 h-3.5 mr-1.5" /> Budget & Wisdom
          </Button>

          <Button
            size="sm"
            variant={activeChapter === "all" ? "default" : "ghost"}
            onClick={() => setActiveChapter("all")}
            className={`rounded-xl text-xs font-semibold shrink-0 ml-auto transition-all ${
              activeChapter === "all" ? "shadow-sm" : "text-muted-foreground hover:text-foreground"
            }`}
          >
            📖 Complete Story
          </Button>
        </div>
      </div>

      {/* 📖 STORY CHAPTERS CONTAINER */}
      <div className="space-y-12">

        {/* ✈️ CHAPTER: THE DEPARTURE & TRANSIT */}
        {(activeChapter === "flights" || activeChapter === "all") && (flights.length > 0 || trip.flight_agent_response) && (
          <section className="space-y-6 animate-in fade-in duration-300">
            <div className="flex items-center justify-between">
              <div>
                <span className="text-xs font-bold text-primary tracking-widest uppercase">Chapter 0</span>
                <h2 className="text-2xl sm:text-3xl font-bold flex items-center gap-2.5 mt-0.5">
                  <Plane className="w-6 h-6 text-primary" /> The Takeoff: Flight Routes & Timings
                </h2>
              </div>
              <Badge variant="secondary" className="px-3 py-1 font-medium text-xs">
                {flights.length} Flight Options Verified
              </Badge>
            </div>

            {flights.length > 0 ? (
            <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
              {flights.map((flight, idx) => (
                <Card
                  key={idx}
                  className="relative overflow-hidden border border-border/80 hover:border-primary/50 transition-all duration-300 shadow-sm hover:shadow-md bg-card/70 backdrop-blur-sm"
                >
                  <div className="absolute top-0 left-0 right-0 h-1.5 bg-gradient-to-r from-sky-400 to-indigo-600" />
                  <CardHeader className="pb-3">
                    <div className="flex justify-between items-start">
                      <div>
                        <CardTitle className="text-lg font-bold flex items-center gap-2">
                          <Plane className="w-4 h-4 text-primary" /> {flight.airline}
                        </CardTitle>
                        <CardDescription className="text-xs font-medium mt-0.5">
                          {flight.flight_number && flight.flight_number !== "N/A" ? `Flight ${flight.flight_number}` : "Direct Flight"}
                        </CardDescription>
                      </div>
                      <Badge variant="outline" className="bg-primary/5 border-primary/20 text-primary font-bold text-sm">
                        {flight.price}
                      </Badge>
                    </div>
                  </CardHeader>

                  <CardContent className="space-y-4 pt-1">
                    <div className="bg-muted/40 p-3.5 rounded-2xl border border-border/60 flex items-center justify-between text-center">
                      <div className="text-left">
                        <p className="text-xs text-muted-foreground">Departs</p>
                        <p className="text-base font-bold text-foreground">{flight.departure_time || "Morning"}</p>
                        <p className="text-xs font-medium text-primary">{trip.startingLocation || "Origin"}</p>
                      </div>

                      <div className="flex flex-col items-center px-2">
                        <span className="text-[11px] font-semibold text-muted-foreground">{flight.duration}</span>
                        <div className="w-16 h-0.5 bg-border relative my-1">
                          <div className="w-2 h-2 rounded-full bg-primary absolute -top-0.5 right-0" />
                        </div>
                        <span className="text-[10px] text-muted-foreground">
                          {flight.stops === 0 ? "Non-stop" : `${flight.stops} stop`}
                        </span>
                      </div>

                      <div className="text-right">
                        <p className="text-xs text-muted-foreground">Arrives</p>
                        <p className="text-base font-bold text-foreground">{flight.arrival_time || "Afternoon"}</p>
                        <p className="text-xs font-medium text-primary">{trip.destination || "Dest"}</p>
                      </div>
                    </div>

                    {flight.url && flight.url !== "N/A" && flight.url !== "TBD" && (
                      <Button asChild size="sm" className="w-full rounded-xl bg-primary hover:bg-primary/90 text-xs font-semibold">
                        <a href={flight.url} target="_blank" rel="noopener noreferrer">
                          Book with {flight.airline} <ChevronRight className="w-3.5 h-3.5 ml-1" />
                        </a>
                      </Button>
                    )}
                  </CardContent>
                </Card>
              ))}
            </div>
            ) : null}

            {trip.flight_agent_response && (
              <Card className="overflow-hidden border border-border/80 bg-card/70 backdrop-blur-sm p-6 shadow-sm">
                <div className="prose prose-sm max-w-none dark:prose-invert">
                  <ReactMarkdown remarkPlugins={[remarkGfm, remarkBreaks]}>
                    {sanitizeAgentMarkdown(trip.flight_agent_response)}
                  </ReactMarkdown>
                </div>
              </Card>
            )}
          </section>
        )}

        {/* 🌅 CHAPTER: DAY-BY-DAY VISUAL NARRATIVE */}
        {days.map((dayPlan) => {
          const isCurrentActive = activeChapter === `day-${dayPlan.day}` || activeChapter === "all";
          if (!isCurrentActive) return null;

          return (
            <section key={dayPlan.day} className="space-y-6 animate-in fade-in duration-300">
              {/* Day Chapter Header */}
              <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-3 p-5 rounded-2xl bg-gradient-to-r from-muted/80 via-muted/50 to-background border border-border/70 shadow-sm">
                <div className="flex items-center gap-3.5">
                  <div className="w-12 h-12 rounded-2xl bg-primary text-primary-foreground font-black text-xl flex items-center justify-center shadow-md">
                    {dayPlan.day}
                  </div>
                  <div>
                    <span className="text-xs font-bold text-primary uppercase tracking-wider">
                      Story Chapter {dayPlan.day}
                    </span>
                    <h3 className="text-2xl font-bold tracking-tight text-foreground">
                      Day {dayPlan.day}: Adventure & Exploration
                    </h3>
                  </div>
                </div>

                {formatDayDate(dayPlan.date) && (
                  <Badge variant="outline" className="self-start sm:self-center px-3 py-1.5 rounded-xl text-xs font-semibold border-border bg-background/80">
                    <CalendarDays className="w-3.5 h-3.5 mr-1.5 text-primary" />
                    {formatDayDate(dayPlan.date)}
                  </Badge>
                )}
              </div>

              {/* Day Narrative Time Slots Grid */}
              <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
                {/* 🌅 MORNING CARD */}
                <div className="relative overflow-hidden rounded-2xl border border-amber-500/20 bg-gradient-to-b from-amber-500/5 via-card to-card p-6 shadow-sm hover:shadow-md transition-all group">
                  <div className="flex items-center justify-between mb-4 pb-3 border-b border-border/60">
                    <div className="flex items-center gap-2.5">
                      <div className="p-2 rounded-xl bg-amber-500/15 text-amber-600 dark:text-amber-400">
                        <Sunrise className="w-5 h-5" />
                      </div>
                      <div>
                        <h4 className="font-bold text-base text-foreground">Morning Horizon</h4>
                        <p className="text-xs text-muted-foreground">Awakening & Discovery</p>
                      </div>
                    </div>
                    <Button
                      size="icon"
                      variant="ghost"
                      className="h-7 w-7 rounded-full text-muted-foreground hover:text-primary"
                      onClick={() => toggleItemCompleted(`day-${dayPlan.day}-morning`)}
                      title="Mark as completed"
                    >
                      <CheckCircle2
                        className={`w-4 h-4 ${
                          completedItems[`day-${dayPlan.day}-morning`]
                            ? "text-green-500 fill-green-500/20"
                            : "text-muted-foreground/50"
                        }`}
                      />
                    </Button>
                  </div>
                  <div className="prose prose-sm max-w-none dark:prose-invert text-muted-foreground leading-relaxed">
                    <ReactMarkdown remarkPlugins={[remarkGfm, remarkBreaks]}>
                      {sanitizeAgentMarkdown(dayPlan.morning)}
                    </ReactMarkdown>
                  </div>
                </div>

                {/* ☀️ AFTERNOON CARD */}
                <div className="relative overflow-hidden rounded-2xl border border-orange-500/20 bg-gradient-to-b from-orange-500/5 via-card to-card p-6 shadow-sm hover:shadow-md transition-all group">
                  <div className="flex items-center justify-between mb-4 pb-3 border-b border-border/60">
                    <div className="flex items-center gap-2.5">
                      <div className="p-2 rounded-xl bg-orange-500/15 text-orange-600 dark:text-orange-400">
                        <Sun className="w-5 h-5" />
                      </div>
                      <div>
                        <h4 className="font-bold text-base text-foreground">Midday Expedition</h4>
                        <p className="text-xs text-muted-foreground">Thrill & Sightseeing</p>
                      </div>
                    </div>
                    <Button
                      size="icon"
                      variant="ghost"
                      className="h-7 w-7 rounded-full text-muted-foreground hover:text-primary"
                      onClick={() => toggleItemCompleted(`day-${dayPlan.day}-afternoon`)}
                      title="Mark as completed"
                    >
                      <CheckCircle2
                        className={`w-4 h-4 ${
                          completedItems[`day-${dayPlan.day}-afternoon`]
                            ? "text-green-500 fill-green-500/20"
                            : "text-muted-foreground/50"
                        }`}
                      />
                    </Button>
                  </div>
                  <div className="prose prose-sm max-w-none dark:prose-invert text-muted-foreground leading-relaxed">
                    <ReactMarkdown remarkPlugins={[remarkGfm, remarkBreaks]}>
                      {sanitizeAgentMarkdown(dayPlan.afternoon)}
                    </ReactMarkdown>
                  </div>
                </div>

                {/* 🌙 EVENING CARD */}
                <div className="relative overflow-hidden rounded-2xl border border-indigo-500/20 bg-gradient-to-b from-indigo-500/5 via-card to-card p-6 shadow-sm hover:shadow-md transition-all group">
                  <div className="flex items-center justify-between mb-4 pb-3 border-b border-border/60">
                    <div className="flex items-center gap-2.5">
                      <div className="p-2 rounded-xl bg-indigo-500/15 text-indigo-600 dark:text-indigo-400">
                        <Sunset className="w-5 h-5" />
                      </div>
                      <div>
                        <h4 className="font-bold text-base text-foreground">Twilight & Feasts</h4>
                        <p className="text-xs text-muted-foreground">Sunset, Food & Vibes</p>
                      </div>
                    </div>
                    <Button
                      size="icon"
                      variant="ghost"
                      className="h-7 w-7 rounded-full text-muted-foreground hover:text-primary"
                      onClick={() => toggleItemCompleted(`day-${dayPlan.day}-evening`)}
                      title="Mark as completed"
                    >
                      <CheckCircle2
                        className={`w-4 h-4 ${
                          completedItems[`day-${dayPlan.day}-evening`]
                            ? "text-green-500 fill-green-500/20"
                            : "text-muted-foreground/50"
                        }`}
                      />
                    </Button>
                  </div>
                  <div className="prose prose-sm max-w-none dark:prose-invert text-muted-foreground leading-relaxed">
                    <ReactMarkdown remarkPlugins={[remarkGfm, remarkBreaks]}>
                      {sanitizeAgentMarkdown(dayPlan.evening)}
                    </ReactMarkdown>
                  </div>
                </div>
              </div>

              {/* Day Footnote & Curated Insider Tip */}
              {dayPlan.notes && (
                <div className="p-4 rounded-xl bg-primary/5 border border-primary/20 flex items-start gap-3">
                  <Lightbulb className="w-5 h-5 text-primary mt-0.5 shrink-0" />
                  <div className="text-xs sm:text-sm text-muted-foreground prose prose-sm max-w-none dark:prose-invert">
                    <strong className="text-foreground font-semibold">Insider Tip for Day {dayPlan.day}: </strong>
                    <ReactMarkdown remarkPlugins={[remarkGfm, remarkBreaks]}>
                      {sanitizeAgentMarkdown(dayPlan.notes)}
                    </ReactMarkdown>
                  </div>
                </div>
              )}
            </section>
          );
        })}

        {/* 🏨 CHAPTER: CURATED STAYS & HAVENS */}
        {(activeChapter === "hotels" || activeChapter === "all") && (hotels.length > 0 || trip.hotel_agent_response) && (
          <section className="space-y-6 animate-in fade-in duration-300">
            <div className="flex items-center justify-between">
              <div>
                <span className="text-xs font-bold text-primary tracking-widest uppercase">Sanctuaries</span>
                <h2 className="text-2xl sm:text-3xl font-bold flex items-center gap-2.5 mt-0.5">
                  <Home className="w-6 h-6 text-primary" /> Where You&apos;ll Rest &amp; Rejuvenate
                </h2>
              </div>
              <Badge variant="secondary" className="px-3 py-1 font-medium text-xs">
                {hotels.length} Recommended Stays
              </Badge>
            </div>

            {hotels.length > 0 ? (
            <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
              {hotels.map((hotel, idx) => (
                <Card
                  key={idx}
                  className="overflow-hidden border border-border/80 hover:border-primary/50 transition-all duration-300 shadow-sm hover:shadow-lg flex flex-col justify-between bg-card"
                >
                  <CardHeader className="bg-muted/30 pb-4">
                    <div className="flex justify-between items-start gap-2">
                      <div>
                        <CardTitle className="text-lg font-bold text-foreground leading-tight">
                          {hotel.hotel_name}
                        </CardTitle>
                        <p className="text-xs text-muted-foreground flex items-center gap-1 mt-1">
                          <MapPin className="w-3.5 h-3.5 text-primary shrink-0" /> {hotel.address}
                        </p>
                      </div>
                      {hotel.rating && (
                        <Badge className="bg-amber-500/15 text-amber-700 dark:text-amber-300 border-amber-500/30 flex items-center gap-1 font-bold shrink-0">
                          <Star className="w-3 h-3 fill-current" /> {hotel.rating}
                        </Badge>
                      )}
                    </div>
                  </CardHeader>

                  <CardContent className="pt-4 space-y-4 flex-1">
                    <div className="p-2.5 rounded-xl bg-primary/5 border border-primary/10 flex justify-between items-center">
                      <span className="text-xs text-muted-foreground font-medium">Rate / Availability</span>
                      <span className="text-sm font-bold text-primary">{hotel.price}</span>
                    </div>

                    {hotel.description && (
                      <p className="text-xs text-muted-foreground line-clamp-3 leading-relaxed">
                        {hotel.description}
                      </p>
                    )}

                    {hotel.amenities && hotel.amenities.length > 0 && (
                      <div>
                        <p className="text-xs font-semibold text-foreground mb-1.5">Top Amenities</p>
                        <div className="flex flex-wrap gap-1.5">
                          {(hotel.amenities || []).slice(0, 4).map((amenity, i) => (
                            <Badge key={i} variant="secondary" className="text-[11px] font-normal px-2 py-0.5 rounded-md">
                              {amenity}
                            </Badge>
                          ))}
                          {hotel.amenities.length > 4 && (
                            <span className="text-[10px] text-muted-foreground self-center">
                              +{hotel.amenities.length - 4} more
                            </span>
                          )}
                        </div>
                      </div>
                    )}
                  </CardContent>

                  {hotel.url && (
                    <div className="p-4 bg-muted/20 border-t border-border/60">
                      <Button asChild size="sm" className="w-full rounded-xl text-xs font-semibold">
                        <a href={hotel.url} target="_blank" rel="noopener noreferrer">
                          Check Availability & Book <Globe className="w-3.5 h-3.5 ml-1.5" />
                        </a>
                      </Button>
                    </div>
                  )}
                </Card>
              ))}
            </div>
            ) : null}

            {trip.hotel_agent_response && (
              <Card className="overflow-hidden border border-border/80 bg-card/70 backdrop-blur-sm p-6 shadow-sm">
                <div className="prose prose-sm max-w-none dark:prose-invert">
                  <ReactMarkdown remarkPlugins={[remarkGfm, remarkBreaks]}>
                    {sanitizeAgentMarkdown(trip.hotel_agent_response)}
                  </ReactMarkdown>
                </div>
              </Card>
            )}
          </section>
        )}

        {/* 🍽️ CHAPTER: CULINARY EXPEDITION */}
        {(activeChapter === "dining" || activeChapter === "all") && (
          <section className="space-y-6 animate-in fade-in duration-300">
            <div className="flex items-center justify-between">
              <div>
                <span className="text-xs font-bold text-primary tracking-widest uppercase">Gastronomy</span>
                <h2 className="text-2xl sm:text-3xl font-bold flex items-center gap-2.5 mt-0.5">
                  <Utensils className="w-6 h-6 text-primary" /> The Flavor Expedition: Dining Highlights
                </h2>
              </div>
              <Badge variant="secondary" className="px-3 py-1 font-medium text-xs">
                {restaurants.length} Curated Culinary Spots
              </Badge>
            </div>

            <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
              {restaurants.map((rest, idx) => (
                <Card
                  key={idx}
                  className="overflow-hidden border border-border/80 hover:border-primary/50 transition-all duration-300 shadow-sm hover:shadow-md bg-card flex flex-col justify-between"
                >
                  <CardHeader className="pb-3">
                    <CardTitle className="text-lg font-bold text-foreground flex items-center gap-2">
                      <Utensils className="w-4 h-4 text-rose-500" /> {rest.name}
                    </CardTitle>
                    {rest.location && (
                      <CardDescription className="text-xs flex items-center gap-1 mt-1">
                        <MapPin className="w-3 h-3 text-muted-foreground" /> {rest.location}
                      </CardDescription>
                    )}
                  </CardHeader>

                  <CardContent className="pt-1 space-y-3 flex-1">
                    {rest.description && (
                      <p className="text-xs sm:text-sm text-muted-foreground leading-relaxed">
                        {rest.description}
                      </p>
                    )}
                  </CardContent>

                  {rest.url && rest.url.trim() !== "" && (
                    <div className="p-4 bg-muted/20 border-t border-border/60">
                      <Button asChild variant="outline" size="sm" className="w-full rounded-xl text-xs font-semibold">
                        <a href={rest.url} target="_blank" rel="noopener noreferrer">
                          Explore Menu / Visit <Globe className="w-3.5 h-3.5 ml-1.5" />
                        </a>
                      </Button>
                    </div>
                  )}
                </Card>
              ))}
            </div>

            {trip.restaurant_agent_response && (
              <Card className="border border-border/80 bg-muted/20 mt-6">
                <CardHeader>
                  <CardTitle className="text-base font-bold flex items-center gap-2">
                    <Sparkles className="w-4 h-4 text-primary" /> Curated Dining Guide & Local Secrets
                  </CardTitle>
                </CardHeader>
                <CardContent>
                  <div className="prose prose-sm max-w-none dark:prose-invert">
                    <ReactMarkdown remarkPlugins={[remarkGfm, remarkBreaks]}>
                      {sanitizeAgentMarkdown(trip.restaurant_agent_response)}
                    </ReactMarkdown>
                  </div>
                </CardContent>
              </Card>
            )}
          </section>
        )}

        {/* 🏛️ CHAPTER: MUST-VISIT LANDMARKS & ATTRACTIONS */}
        {(activeChapter === "attractions" || activeChapter === "all") && attractions.length > 0 && (
          <section className="space-y-6 animate-in fade-in duration-300">
            <div>
              <span className="text-xs font-bold text-primary tracking-widest uppercase">Highlights</span>
              <h2 className="text-2xl sm:text-3xl font-bold flex items-center gap-2.5 mt-0.5">
                <Landmark className="w-6 h-6 text-primary" /> Iconic Attractions & Hidden Wonders
              </h2>
            </div>

            <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
              {attractions.map((attraction, idx) => (
                <Card
                  key={idx}
                  className="group border border-border/80 hover:border-primary/50 transition-all duration-300 shadow-sm hover:shadow-md bg-card"
                >
                  <CardHeader className="pb-2">
                    <CardTitle className="text-base font-bold group-hover:text-primary transition-colors flex items-center gap-2">
                      <Landmark className="w-4 h-4 text-primary" /> {attraction.name}
                    </CardTitle>
                  </CardHeader>
                  {attraction.description && (
                    <CardContent>
                      <p className="text-xs sm:text-sm text-muted-foreground leading-relaxed">
                        {attraction.description}
                      </p>
                    </CardContent>
                  )}
                </Card>
              ))}
            </div>

            {trip.destination_agent_response && (
              <Card className="border border-border/80 bg-muted/20 mt-6">
                <CardHeader>
                  <CardTitle className="text-base font-bold flex items-center gap-2">
                    <Compass className="w-4 h-4 text-primary" /> Deep Destination Insights & Culture
                  </CardTitle>
                </CardHeader>
                <CardContent>
                  <div className="prose prose-sm max-w-none dark:prose-invert">
                    <ReactMarkdown remarkPlugins={[remarkGfm, remarkBreaks]}>
                      {sanitizeAgentMarkdown(trip.destination_agent_response)}
                    </ReactMarkdown>
                  </div>
                </CardContent>
              </Card>
            )}
          </section>
        )}

        {/* 💰 CHAPTER: BUDGET OPTIMIZER & TRAVEL WISDOM */}
        {(activeChapter === "budget" || activeChapter === "all") && (
          <section className="space-y-6 animate-in fade-in duration-300">
            <div>
              <span className="text-xs font-bold text-primary tracking-widest uppercase">Financial Masterplan</span>
              <h2 className="text-2xl sm:text-3xl font-bold flex items-center gap-2.5 mt-0.5">
                <Receipt className="w-6 h-6 text-primary" /> Budget Allocation & Smart Travel Hacks
              </h2>
            </div>

            <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
              <Card className="border border-border/80 bg-card shadow-sm p-6 space-y-4">
                <h3 className="text-lg font-bold flex items-center gap-2 text-foreground">
                  <TrendingDown className="w-5 h-5 text-emerald-500" /> Cost Optimization Highlights
                </h3>
                <ul className="space-y-3">
                  {budgetInsights.map((insight, idx) => (
                    <li key={idx} className="flex items-start gap-3 text-xs sm:text-sm text-muted-foreground">
                      <span className="w-5 h-5 rounded-full bg-emerald-500/10 text-emerald-600 dark:text-emerald-400 font-bold flex items-center justify-center shrink-0 text-xs mt-0.5">
                        ✓
                      </span>
                      <span>{insight}</span>
                    </li>
                  ))}
                </ul>
              </Card>

              <Card className="border border-border/80 bg-card shadow-sm p-6 space-y-4">
                <h3 className="text-lg font-bold flex items-center gap-2 text-foreground">
                  <Lightbulb className="w-5 h-5 text-amber-500" /> Essential Traveler Tips
                </h3>
                <ul className="space-y-3">
                  {tips.map((tip, idx) => (
                    <li key={idx} className="flex items-start gap-3 text-xs sm:text-sm text-muted-foreground">
                      <span className="w-5 h-5 rounded-full bg-amber-500/10 text-amber-600 dark:text-amber-400 font-bold flex items-center justify-center shrink-0 text-xs mt-0.5">
                        {idx + 1}
                      </span>
                      <span>{tip}</span>
                    </li>
                  ))}
                </ul>
              </Card>
            </div>

            {trip.budget_agent_response && (
              <Card className="border border-border/80 bg-muted/20 mt-6">
                <CardHeader>
                  <CardTitle className="text-base font-bold flex items-center gap-2">
                    <DollarSign className="w-4 h-4 text-primary" /> Complete Financial Breakdown & Itemized Audit
                  </CardTitle>
                </CardHeader>
                <CardContent>
                  <div className="prose prose-sm max-w-none dark:prose-invert">
                    <ReactMarkdown remarkPlugins={[remarkGfm, remarkBreaks]}>
                      {sanitizeAgentMarkdown(trip.budget_agent_response)}
                    </ReactMarkdown>
                  </div>
                </CardContent>
              </Card>
            )}
          </section>
        )}
      </div>
    </div>
  );
}
