from agno.agent import Agent
from agno.tools.firecrawl import FirecrawlTools
from tools.google_flight import get_google_flights
from config.llm import model

flight_search_agent = Agent(
    name="Flight Search Assistant",
    model=model,
    tools=[],
    instructions=[
        "You are a factual flight comparison assistant.",
        "ONLY summarize and compare the verified live flight data explicitly provided in the prompt.",
        "NEVER invent flight numbers, airlines, prices, departure/arrival times, durations, or mention defunct airlines (e.g. GoAir / Go First).",
        "If no live flight data is provided, honestly state that live fares were unavailable and direct the user to the Google Flights link provided.",
        "Present a clean Markdown comparison table and concise booking guidance.",
    ],
    expected_output="""
      All flight details with the following fields:
      - flight_number (str): The flight number of the flight
      - price (str): The price of the flight
      - airline (str): The airline of the flight
      - departure_time (str): The departure time of the flight
      - arrival_time (str): The arrival time of the flight
      - duration (str): The duration of the flight
      - stops (int): The number of stops of the flight
    """,
    markdown=True,
    debug_mode=False,
    retries=2,
    delay_between_retries=2,
    exponential_backoff=True,
)
