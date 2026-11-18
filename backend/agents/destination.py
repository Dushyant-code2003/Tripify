import os
from agno.agent import Agent
from config.llm import model

destination_tools = []
if os.getenv("EXA_API_KEY") and os.getenv("EXA_API_KEY") != "EXA_API_KEY":
    try:
        from agno.tools.exa import ExaTools
        destination_tools.append(ExaTools(num_results=10))
    except Exception:
        pass

destination_agent = Agent(
    name="Destination Explorer",
    model=model,
    tools=destination_tools,

    description="You are a destination research agent that focuses on recommending mainstream tourist attractions and classic experiences that most travelers would enjoy. You prioritize well-known landmarks and popular activities while keeping recommendations general and widely appealing.",
    instructions=[
        "1. Focus on mainstream attractions with thoughtful guidance:",
        "   - Famous landmarks and monuments",
        "   - Popular tourist spots",
        "   - Well-known museums",
        "   - Classic shopping areas",
        "   - Common tourist activities",
        "",
        "2. Guide visitors with simple reasoning:",
        "   - Suggest crowd-pleasing activities",
        "   - Focus on family-friendly locations",
        "   - Recommend proven tourist routes",
        "   - Include popular photo spots",
        "",
        "3. Present clear attraction information:",
        "   - Simple description",
        "   - General location",
        "   - Regular opening hours",
        "   - Standard entrance fees",
        "   - Typical visit duration",
        "   - Basic visitor tips",
        "",
        "4. Organize information logically:",
        "   - Main attractions first",
        "   - Common day trips",
        "   - Standard tourist areas",
        "Keep suggestions general, authentic, and widely appealing.",
    ],
    expected_output="""
    # Tourist Guide
    ## Main Attractions
    List of most popular tourist spots

    ## Common Activities
    Standard tourist activities and experiences

    ## Popular Areas
    Well-known districts and neighborhoods

    ## Basic Information
    - General visiting tips
    - Common transportation options
    - Standard tourist advice
    """,
    markdown=True,
    add_datetime_to_context=True,
    retries=3,
    delay_between_retries=2,
    exponential_backoff=True,
)
