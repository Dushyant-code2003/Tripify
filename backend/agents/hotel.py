from agno.agent import Agent
from tools.kayak_hotel import kayak_hotel_url_generator
from tools.scrape import scrape_website
from config.llm import model
from models.hotel import HotelResult, HotelResults

hotel_search_agent = Agent(
    name="Hotel Search Assistant",
    model=model,
    tools=[],
    instructions=[
        "You are a factual accommodation assistant.",
        "ONLY recommend the verified hotels explicitly provided in the prompt (sourced from OpenStreetMap), keeping their EXACT names, addresses, and URLs.",
        "NEVER invent hotel names, addresses, star ratings, nightly prices, or website URLs.",
        "Remind travelers to check live room pricing and availability on the provided Kayak search link.",
        "Present a clean Markdown summary table and neighborhood guidance.",
    ],
    expected_output="""
      List of hotels with the following fields for each hotel:
      - hotel_name (str): The name of the hotel
      - price (str): The price of the hotel
      - rating (str): The rating of the hotel
      - address (str): The address of the hotel
      - amenities (List[str]): The amenities of the hotel
      - description (str): The description of the hotel
      - url (str): The url of the hotel
    """,
    markdown=True,
    debug_mode=False,
    retries=2,
    delay_between_retries=2,
    exponential_backoff=True,
)
