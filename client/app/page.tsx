"use client";

import React, { useState } from "react";
import {
  MapPin,
  Compass,
  Plane,
  Calendar,
  Sparkles,
  BookOpen,
  ArrowRight,
  Luggage,
  Volume2,
  CheckCircle2,
  Clock,
  Layers,
  Award,
  ShieldCheck,
  TrendingDown,
  Utensils,
  Home as HomeIcon,
  Sunrise,
  Sunset,
  ChevronRight,
  Share2,
} from "lucide-react";
import { Button } from "@/components/ui/button";
import { Card, CardContent, CardHeader, CardTitle, CardDescription } from "@/components/ui/card";
import { Badge } from "@/components/ui/badge";
import { Separator } from "@/components/ui/separator";
import Link from "next/link";

const agentDossiers = [
  {
    id: "explorer",
    role: "The Explorer",
    title: "Destination Intelligence",
    icon: Compass,
    color: "text-emerald-500 bg-emerald-500/10 border-emerald-500/20",
    quote: "I look past the tourist traps into the true heartbeat of the land.",
    description: "Analyzes seasonal weather, cultural landmarks, secret viewpoints, and local lore to build the foundational tapestry of your voyage.",
  },
  {
    id: "aviator",
    role: "The Aviator",
    title: "Flight Radar Trajectory",
    icon: Plane,
    color: "text-sky-500 bg-sky-500/10 border-sky-500/20",
    quote: "Connecting origins to horizons with real-time flight routes.",
    description: "Queries Google Flights and airline matrices to balance fare economics, flight duration, and painless departure timing.",
  },
  {
    id: "innkeeper",
    role: "The Innkeeper",
    title: "Sanctuaries & Havens",
    icon: HomeIcon,
    color: "text-indigo-500 bg-indigo-500/10 border-indigo-500/20",
    quote: "Where you rest shapes how you remember the dream.",
    description: "Discovers beachfront cottages, heritage villas, and boutique stays filtered strictly by guest ratings, safety, and ambiance.",
  },
  {
    id: "epicurean",
    role: "The Epicurean",
    title: "Culinary Chronicles",
    icon: Utensils,
    color: "text-rose-500 bg-rose-500/10 border-rose-500/20",
    quote: "Every spice tells the history of the soil it was grown on.",
    description: "Maps iconic local eateries, fresh catch shacks, family tavernas, and artisan breakfast nooks tailored to your palate.",
  },
  {
    id: "chronologist",
    role: "The Chronologist",
    title: "Pacing & Narrative Design",
    icon: Clock,
    color: "text-amber-500 bg-amber-500/10 border-amber-500/20",
    quote: "A great trip is a symphony: morning wonder, midday thrill, evening peace.",
    description: "Harmonizes geographical distances so you never rush, dividing days into balanced dawn, midday, and twilight chapters.",
  },
  {
    id: "treasurer",
    role: "The Treasurer",
    title: "Budget Optimization",
    icon: TrendingDown,
    color: "text-violet-500 bg-violet-500/10 border-violet-500/20",
    quote: "Maximum wonder without the sting of financial strain.",
    description: "Audits every rupee, dollar, and euro, calculating dynamic cost distributions and unlocking insider price-saving hacks.",
  },
];

const sampleStoryScenes = [
  {
    scene: "Prologue",
    title: "The Flight to the Golden Coast",
    time: "06:30 AM • Departure",
    text: "As Delhi fades into the dawn mist, IndiGo 6E takes flight over the Deccan plateau. Within two hours, the Arabian Sea glimmers below in shades of turquoise.",
    tag: "Air Transit",
  },
  {
    scene: "Chapter I",
    title: "Anjuna Sunset & Bohemian Feasts",
    time: "05:45 PM • Twilight",
    text: "Scooters parked near the red laterite cliffs. The scent of woodsmoke and coconut curry drifts from Gunpowder garden. Sunset turns the waves into molten brass.",
    tag: "Coastal Magic",
  },
  {
    scene: "Chapter II",
    title: "The Fortress on the Sea",
    time: "10:00 AM • Midday",
    text: "Standing atop Aguada Fort's 17th-century ramparts where Portuguese galleons once anchored. Below, dolphin pods break the calm morning tide.",
    tag: "Historic Wonders",
  },
];

export default function Home() {
  const [selectedAgent, setSelectedAgent] = useState(agentDossiers[0]);
  const [activeScene, setActiveScene] = useState(0);

  return (
    <div className="min-h-screen bg-background text-foreground selection:bg-primary selection:text-primary-foreground">
      {/* 📰 BBC-STYLE EDITORIAL HERO COVER */}
      <section className="relative overflow-hidden border-b border-border bg-gradient-to-b from-card via-background to-background py-16 sm:py-24 lg:py-32 px-4 sm:px-6 lg:px-8">
        <div className="absolute inset-0 bg-[linear-gradient(to_right,#80808012_1px,transparent_1px),linear-gradient(to_bottom,#80808012_1px,transparent_1px)] bg-[size:32px_32px] pointer-events-none" />

        <div className="relative max-w-5xl mx-auto space-y-8 text-center">
          <div className="inline-flex items-center gap-2 px-3.5 py-1.5 rounded-full border border-primary/20 bg-primary/5 text-primary text-xs font-bold uppercase tracking-widest">
            <Sparkles className="w-3.5 h-3.5" /> An Interactive Travel Storytelling Feature • By Tripify
          </div>

          <h1 className="text-4xl sm:text-6xl lg:text-7xl font-black tracking-tight text-foreground leading-[1.08]">
            Travel Is Not An Itinerary. <br />
            <span className="bg-gradient-to-r from-primary via-accent to-primary bg-clip-text text-transparent underline decoration-primary/30 decoration-wavy underline-offset-8">
              It Is A Living Story.
            </span>
          </h1>

          <p className="text-lg sm:text-xl text-muted-foreground font-light max-w-3xl mx-auto leading-relaxed">
            Experience the next era of visual travel journalism. Six autonomous AI agents collaborate in real-time to inscribe your personal chronicle—complete with live airfare, handpicked sanctuaries, authentic flavors, and chapter-by-chapter pacing.
          </p>

          <div className="flex flex-wrap items-center justify-center gap-4 pt-4">
            <Link href="/plan">
              <Button size="lg" className="rounded-2xl px-8 py-6 text-base font-bold shadow-xl bg-primary hover:bg-primary/90 text-primary-foreground group">
                <BookOpen className="w-5 h-5 mr-2.5 group-hover:scale-110 transition-transform" />
                Inscribe Your Odyssey
                <ArrowRight className="w-4 h-4 ml-2 group-hover:translate-x-1 transition-transform" />
              </Button>
            </Link>
            <Link href="/plans">
              <Button size="lg" variant="outline" className="rounded-2xl px-6 py-6 text-base font-medium border-border hover:bg-muted/50">
                <Luggage className="w-4 h-4 mr-2 text-primary" />
                Browse Travel Anthology
              </Button>
            </Link>
          </div>

          <div className="pt-10 flex flex-wrap items-center justify-center gap-6 text-xs text-muted-foreground font-medium uppercase tracking-wider border-t border-border/60 max-w-2xl mx-auto">
            <span className="flex items-center gap-1.5">
              <Clock className="w-3.5 h-3.5 text-primary" /> 60-Sec Multi-Agent Generation
            </span>
            <span>•</span>
            <span className="flex items-center gap-1.5">
              <Plane className="w-3.5 h-3.5 text-primary" /> Live Google Flight Radar
            </span>
            <span>•</span>
            <span className="flex items-center gap-1.5">
              <ShieldCheck className="w-3.5 h-3.5 text-primary" /> Verified Local Intelligence
            </span>
          </div>
        </div>
      </section>

      {/* 📖 ACT I: THE SCROLLYTELLING PROLOGUE */}
      <section className="max-w-4xl mx-auto px-4 sm:px-6 py-20 space-y-12">
        <div className="space-y-4 text-center sm:text-left">
          <span className="text-xs font-bold text-primary tracking-widest uppercase">Act I: The Prologue</span>
          <h2 className="text-3xl sm:text-4xl font-extrabold tracking-tight">
            The Chaos of 40 Tabs vs The Living Chronicle
          </h2>
        </div>

        <div className="grid grid-cols-1 md:grid-cols-2 gap-8 items-stretch">
          <Card className="border-destructive/30 bg-destructive/5 rounded-3xl p-6 sm:p-8 flex flex-col justify-between space-y-6">
            <div className="space-y-4">
              <Badge variant="destructive" className="text-xs uppercase tracking-wider">The Old Dilemma</Badge>
              <h3 className="text-xl font-bold text-foreground">Fragmented & Exhausting</h3>
              <p className="text-sm text-muted-foreground leading-relaxed">
                Juggling flight aggregators, generic blog lists, sponsored hotel ads, and scattered spreadsheets. By the time you board the plane, you are already weary from planning.
              </p>
            </div>
            <div className="p-4 rounded-2xl bg-background/80 border border-destructive/20 text-xs text-destructive space-y-1.5 font-mono">
              <p>❌ Conflicting airport transit info</p>
              <p>❌ Hidden fees and tourist traps</p>
              <p>❌ Ill-paced, exhausting schedules</p>
            </div>
          </Card>

          <Card className="border-primary/40 bg-primary/5 rounded-3xl p-6 sm:p-8 flex flex-col justify-between space-y-6 shadow-md">
            <div className="space-y-4">
              <Badge className="bg-primary text-primary-foreground text-xs uppercase tracking-wider">The Tripify Story</Badge>
              <h3 className="text-xl font-bold text-foreground">Harmonized & Living</h3>
              <p className="text-sm text-muted-foreground leading-relaxed">
                A single narrative prompt summons 6 autonomous agents who price, verify, schedule, and author an interactive visual odyssey tailored solely to your fellowship.
              </p>
            </div>
            <div className="p-4 rounded-2xl bg-background/80 border border-primary/30 text-xs text-primary space-y-1.5 font-mono">
              <p>✓ Live verified flight fares</p>
              <p>✓ Dawn-to-dusk narrative pacing</p>
              <p>✓ Handpicked sanctuaries & feasts</p>
            </div>
          </Card>
        </div>

        <blockquote className="border-l-4 border-primary pl-6 py-4 my-10 italic text-xl sm:text-2xl text-foreground font-serif leading-relaxed bg-muted/20 rounded-r-2xl">
          “Travel planning was never meant to be a logistical spreadsheet. It was meant to be the opening chapter of a lifelong memory.”
        </blockquote>
      </section>

      {/* 🤖 ACT II: THE COUNCIL OF SIX */}
      <section className="bg-muted/30 border-y border-border py-20 px-4 sm:px-6 lg:px-8">
        <div className="max-w-6xl mx-auto space-y-12">
          <div className="text-center space-y-3 max-w-2xl mx-auto">
            <span className="text-xs font-bold text-primary tracking-widest uppercase">Act II: The Intelligence</span>
            <h2 className="text-3xl sm:text-4xl font-extrabold tracking-tight">
              The Council of Six Autonomous Agents
            </h2>
            <p className="text-sm text-muted-foreground">
              Click on any specialist below to inspect how they orchestrate your narrative.
            </p>
          </div>

          <div className="grid grid-cols-2 sm:grid-cols-3 lg:grid-cols-6 gap-3">
            {agentDossiers.map((agent) => {
              const Icon = agent.icon;
              const isSelected = selectedAgent.id === agent.id;
              return (
                <button
                  key={agent.id}
                  onClick={() => setSelectedAgent(agent)}
                  className={`p-4 rounded-2xl border text-left transition-all flex flex-col justify-between h-32 ${
                    isSelected
                      ? "bg-card border-primary shadow-lg ring-2 ring-primary/20"
                      : "bg-card/50 border-border/60 hover:bg-card hover:border-border"
                  }`}
                >
                  <div className={`p-2 rounded-xl w-fit ${agent.color}`}>
                    <Icon className="w-5 h-5" />
                  </div>
                  <div>
                    <p className="text-xs font-bold text-foreground leading-tight">{agent.role}</p>
                    <p className="text-[10px] text-muted-foreground">{agent.title}</p>
                  </div>
                </button>
              );
            })}
          </div>

          <Card className="border border-border/80 bg-card rounded-3xl p-6 sm:p-10 shadow-xl">
            <div className="grid grid-cols-1 lg:grid-cols-12 gap-8 items-center">
              <div className="lg:col-span-4 space-y-4">
                <div className={`p-4 rounded-2xl w-fit ${selectedAgent.color}`}>
                  {React.createElement(selectedAgent.icon, { className: "w-8 h-8" })}
                </div>
                <div>
                  <span className="text-xs font-bold text-primary uppercase tracking-wider">Agent Dossier</span>
                  <h3 className="text-2xl font-bold text-foreground">{selectedAgent.role}</h3>
                  <p className="text-sm text-muted-foreground font-medium">{selectedAgent.title}</p>
                </div>
              </div>

              <div className="lg:col-span-8 space-y-4 border-t lg:border-t-0 lg:border-l border-border/60 pt-6 lg:pt-0 lg:pl-8">
                <p className="font-serif italic text-lg sm:text-xl text-foreground/90 leading-relaxed">
                  “{selectedAgent.quote}”
                </p>
                <Separator className="bg-border/60" />
                <p className="text-sm text-muted-foreground leading-relaxed">
                  {selectedAgent.description}
                </p>
              </div>
            </div>
          </Card>
        </div>
      </section>

      {/* 🎬 ACT III: THE LIVING DEMONSTRATION */}
      <section className="max-w-5xl mx-auto px-4 sm:px-6 py-20 space-y-12">
        <div className="text-center space-y-3 max-w-2xl mx-auto">
          <span className="text-xs font-bold text-primary tracking-widest uppercase">Act III: The Living Demonstration</span>
          <h2 className="text-3xl sm:text-4xl font-extrabold tracking-tight">
            A Glimpse into an Inscribed Chronicle
          </h2>
          <p className="text-sm text-muted-foreground">
            Step through an interactive sample journey authored by Tripify for travelers heading to Goa.
          </p>
        </div>

        <div className="flex justify-center gap-2">
          {sampleStoryScenes.map((s, idx) => (
            <Button
              key={idx}
              size="sm"
              variant={activeScene === idx ? "default" : "outline"}
              onClick={() => setActiveScene(idx)}
              className="rounded-xl text-xs font-bold"
            >
              {s.scene}
            </Button>
          ))}
        </div>

        <Card className="relative overflow-hidden border border-border/80 bg-gradient-to-br from-card to-muted/40 rounded-3xl p-6 sm:p-10 shadow-2xl">
          <div className="flex justify-between items-start mb-6">
            <div>
              <Badge className="bg-primary/10 text-primary border-primary/20 text-xs font-bold mb-2">
                {sampleStoryScenes[activeScene].tag}
              </Badge>
              <h3 className="text-2xl sm:text-3xl font-extrabold text-foreground">
                {sampleStoryScenes[activeScene].title}
              </h3>
              <p className="text-xs text-muted-foreground mt-1 flex items-center gap-1.5 font-medium">
                <Clock className="w-3.5 h-3.5 text-primary" /> {sampleStoryScenes[activeScene].time}
              </p>
            </div>
          </div>

          <p className="text-base sm:text-lg text-muted-foreground font-light leading-relaxed mb-8">
            {sampleStoryScenes[activeScene].text}
          </p>

          <div className="flex items-center justify-between pt-6 border-t border-border/60">
            <span className="text-xs text-muted-foreground font-medium">
              Chronicle Scene {activeScene + 1} of {sampleStoryScenes.length}
            </span>
            <div className="flex gap-2">
              <Button
                size="sm"
                variant="ghost"
                disabled={activeScene === 0}
                onClick={() => setActiveScene((prev) => Math.max(0, prev - 1))}
                className="rounded-xl text-xs"
              >
                Previous
              </Button>
              <Button
                size="sm"
                variant="outline"
                disabled={activeScene === sampleStoryScenes.length - 1}
                onClick={() => setActiveScene((prev) => Math.min(sampleStoryScenes.length - 1, prev + 1))}
                className="rounded-xl text-xs font-semibold"
              >
                Next Scene <ChevronRight className="w-3.5 h-3.5 ml-1" />
              </Button>
            </div>
          </div>
        </Card>
      </section>

      {/* 🚀 EPILOGUE */}
      <section className="border-t border-border bg-gradient-to-br from-primary/10 via-background to-accent/10 py-20 px-4 sm:px-6 text-center">
        <div className="max-w-3xl mx-auto space-y-6">
          <span className="text-xs font-bold text-primary tracking-widest uppercase">Epilogue</span>
          <h2 className="text-3xl sm:text-5xl font-extrabold tracking-tight text-foreground">
            Your Story Is Waiting To Be Inscribed.
          </h2>
          <p className="text-base sm:text-lg text-muted-foreground font-light max-w-xl mx-auto leading-relaxed">
            Tell us where your curiosity points. In less than 60 seconds, our 6 AI specialists will author your complete visual chronicle.
          </p>
          <div className="pt-4">
            <Link href="/plan">
              <Button size="lg" className="rounded-2xl px-10 py-7 text-lg font-bold shadow-2xl bg-primary hover:bg-primary/90 text-primary-foreground group">
                <Sparkles className="w-5 h-5 mr-2.5 group-hover:rotate-12 transition-transform" />
                Start Crafting with Tripify
                <ArrowRight className="w-5 h-5 ml-2.5 group-hover:translate-x-1.5 transition-transform" />
              </Button>
            </Link>
          </div>
        </div>
      </section>
    </div>
  );
}
