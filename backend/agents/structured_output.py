import asyncio
from typing import TypeVar, Type, Any
from pydantic import BaseModel
from agno.agent import Agent
from loguru import logger
from config.llm import model
import json
import re
from pydantic import ValidationError

T = TypeVar("T", bound=BaseModel)


def clean_json_string(json_str: str) -> str:
    """
    Clean a JSON string by removing markdown code blocks, extracting outer braces, and trimming whitespace.
    """
    if not json_str:
        return "{}"

    # Remove markdown code blocks ```json ... ```
    cleaned = re.sub(r"```(?:json)?\s*([\s\S]*?)\s*```", r"\1", json_str)
    cleaned = cleaned.strip()

    # If valid JSON already
    try:
        json.loads(cleaned)
        return cleaned
    except Exception:
        pass

    # Try to find outermost JSON object { ... }
    match = re.search(r"(\{[\s\S]*\})", json_str)
    if match:
        candidate = match.group(1).strip()
        try:
            json.loads(candidate)
            return candidate
        except Exception:
            return candidate

    return cleaned



async def convert_to_model(input_text: str, target_model: Type[T]) -> str:
    """
    Convert input text into a specified Pydantic model using an Agno agent.

    Args:
        input_text (str): The input text to convert
        target_model (Type[T]): The target Pydantic model class

    Returns:
        str: A JSON string that matches the model schema
    """

    logger.info(
        f"Converting input text to model: {target_model.__name__} ({len(input_text)} chars)"
    )

    structured_output_agent = Agent(
        model=model,
        description=(
            "You are an expert at extracting structured travel planning information from unstructured, free-form user inputs. "
            "Given a detailed user message, travel description, or conversation, your goal is to accurately populate a predefined trip schema. "
        ),
        instructions=[
            "Your task is to convert the input text into a valid JSON that matches the model schema exactly.",
            "You must return ONLY the JSON object that matches the schema exactly - no other output.",
            "When formatting text fields, you must:",
            "- Use minimal, consistent formatting throughout",
            "- Apply appropriate list formatting",
            "- Format dates, times and structured data consistently",
            "- Structure text concisely and clearly",
        ],
        markdown=True,
        expected_output="""
            A valid JSON object that matches the provided schema.
            Text fields should be clean and consistently formatted.
            Do not include any explanations or additional text - return only the JSON object.
            Without ```json or ```
        """,
    )

    schema = target_model.model_json_schema()
    schema_str = json.dumps(schema, indent=2)

    # Create the prompt with model schema and clear instructions
    prompt = f"""
    Your task is to convert the input text into a valid JSON object that exactly matches the provided schema.
    Do not include any explanations or additional text - return only the JSON object.

    Model schema:
    {schema_str}

    Rules:
    - Output must be valid JSON
    - All required fields must be included
    - Field types must match schema exactly
    - No extra fields allowed
    - Validate all constraints (min/max values, regex patterns, etc)

    Text Formatting Requirements:
    - Use consistent, clean text formatting throughout all string fields
    - For list items, use bullet points (•) instead of asterisks (*)
    - Minimize indentation and whitespace in text fields
    - Use line breaks sparingly and consistently
    - Avoid formatting characters like asterisks (*) in text
    - Don't include unnecessary prefixes or labels in text content
    - Format times, dates, durations, and prices consistently
    - Make sure all fields contain data appropriate for their purpose

    Input text to convert:
    {input_text}
    """

    # Get structured response from the agent with timeout
    try:
        response = await asyncio.wait_for(structured_output_agent.arun(prompt), timeout=45.0)
        raw_content = getattr(response, "content", "")
        if not raw_content and hasattr(response, "messages") and response.messages:
            raw_content = response.messages[-1].content

        json_string = clean_json_string(raw_content)
        logger.info(f"Structured output agent response: {json_string[:300]}...")

        # Parse the JSON string
        try:
            parsed = json.loads(json_string)
            if isinstance(parsed, dict):
                return json_string
        except json.JSONDecodeError as json_err:
            logger.warning(f"JSON parsing error ({json_err}). Creating fallback schema instance.")

        # Construct fallback schema instance
        try:
            fallback_instance = target_model.model_construct(
                day_by_day_plan=[],
                hotels=[],
                attractions=[],
                flights=[],
                restaurants=[],
                budget_insights=["Check budget details in the summary tabs."],
                tips=["Curated with Tripify AI."],
            )
            return fallback_instance.model_dump_json()
        except Exception:
            return json.dumps({
                "day_by_day_plan": [],
                "hotels": [],
                "attractions": [],
                "flights": [],
                "restaurants": [],
                "budget_insights": [],
                "tips": []
            })

    except Exception as e:
        logger.error(f"Structured agent run failed: {str(e)}. Returning default schema.")
        return json.dumps({
            "day_by_day_plan": [],
            "hotels": [],
            "attractions": [],
            "flights": [],
            "restaurants": [],
            "budget_insights": [],
            "tips": []
        })

