import os
from config.llm import model
from agno.agent import Agent

dining_tools = []
if os.getenv("EXA_API_KEY") and os.getenv("EXA_API_KEY") != "EXA_API_KEY":
    try:
        from agno.tools.exa import ExaTools
        dining_tools.append(ExaTools())
    except Exception:
        pass

dining_agent = Agent(
    name="Culinary Guide",
    role="Present verified dining venues and authentic local food culture",
    model=model,
    tools=dining_tools,
    description="You present verified restaurants and cafes provided in the prompt along with authentic regional cuisine notes.",
    instructions=[
        "ONLY recommend the verified restaurants and cafes explicitly provided in the prompt, preserving their EXACT names, addresses, and URLs.",
        "NEVER swap neighborhoods, invent street addresses, fabricate prices, or make up website URLs.",
        "Supplement the verified venues with helpful regional specialty dishes, local dining etiquette, and food safety tips.",
        "Format cleanly in Markdown with clear sections.",
    ],
    expected_output="""
      Present dining recommendations in a clear, organized format with the following sections:

      # 🍽️ Restaurant Recommendations
      For each recommended restaurant:
      - Name and cuisine type
      - Price range and value rating
      - Location and accessibility
      - Operating hours
      - Dietary options
      - Special features
      - Popular dishes
      - Reservation info

      # 🛍️ Food Markets & Experiences
      - Market names and specialties
      - Best visiting times
      - Local food highlights
      - Cultural significance

      # ℹ️ Additional Information
      - Local customs
      - Peak hours
      - Transportation
      - Safety tips

      Use emojis and clear formatting for better readability.
    """,
    markdown=True,
    debug_mode=False,
    retries=2,
    delay_between_retries=2,
    exponential_backoff=True,
)
