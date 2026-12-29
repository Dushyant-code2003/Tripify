import os
from dotenv import load_dotenv
from loguru import logger

load_dotenv()

def get_configured_models():
    """
    Dynamically configure LLM models based on environment variables.
    Supports:
      - 'gemini' (Google Gemini API via agno.models.google)
      - 'openrouter' (OpenRouter API via agno.models.openrouter)
      - 'openai' (OpenAI API via agno.models.openai)
      - 'ollama' (Local LLM via Ollama: agno.models.ollama)
      - 'local' (Local LLM via OpenAI-compatible endpoint: e.g., LM Studio, vLLM)
    """
    provider = os.getenv("LLM_PROVIDER", "").lower()

    if not provider:
        if os.getenv("OPENROUTER_API_KEY"):
            provider = "openrouter"
        elif os.getenv("GEMINI_API_KEY") or os.getenv("GOOGLE_API_KEY"):
            provider = "gemini"
        elif os.getenv("OPENAI_API_KEY"):
            provider = "openai"
        else:
            provider = "gemini"

    logger.info(f"Configuring LLM provider: {provider}")

    if provider == "gemini":
        from agno.models.google import Gemini
        gemini_model_id = os.getenv("GEMINI_MODEL_ID", "gemini-3.5-flash-lite")
        gemini_key = os.getenv("GEMINI_API_KEY")
        primary_model = Gemini(id=gemini_model_id, api_key=gemini_key, temperature=0.3)
        secondary_model = Gemini(id=os.getenv("GEMINI_SECONDARY_MODEL_ID", "gemini-3.7-flash"), api_key=gemini_key, temperature=0.1)
        model_zero = Gemini(id=gemini_model_id, api_key=gemini_key, temperature=0.0)
        return primary_model, secondary_model, model_zero


    elif provider == "openrouter":
        from agno.models.openrouter import OpenRouter
        model_id = os.getenv("OPENROUTER_MODEL_ID", "google/gemini-2.0-flash-001")
        max_tokens = int(os.getenv("OPENROUTER_MAX_TOKENS", "2500"))
        primary_model = OpenRouter(id=model_id, temperature=0.3, max_tokens=max_tokens)
        secondary_model = OpenRouter(id=os.getenv("OPENROUTER_SECONDARY_MODEL_ID", "openai/gpt-4o"), temperature=0.1, max_tokens=max_tokens)
        model_zero = OpenRouter(id=model_id, temperature=0.1, max_tokens=max_tokens)
        return primary_model, secondary_model, model_zero

    elif provider == "openai":
        from agno.models.openai import OpenAIChat
        openai_model_id = os.getenv("OPENAI_MODEL_ID", "gpt-4o")
        primary_model = OpenAIChat(id=openai_model_id, temperature=0.3)
        secondary_model = OpenAIChat(id=openai_model_id, temperature=0.1)
        model_zero = OpenAIChat(id=openai_model_id, temperature=0.0)
        return primary_model, secondary_model, model_zero

    elif provider == "ollama":
        from agno.models.ollama import Ollama
        ollama_model_id = os.getenv("OLLAMA_MODEL_ID", "llama3.2")
        ollama_host = os.getenv("OLLAMA_HOST", "http://localhost:11434")
        primary_model = Ollama(id=ollama_model_id, host=ollama_host)
        secondary_model = Ollama(id=ollama_model_id, host=ollama_host)
        model_zero = Ollama(id=ollama_model_id, host=ollama_host)
        return primary_model, secondary_model, model_zero

    elif provider == "local":
        from agno.models.openai import OpenAIChat
        base_url = os.getenv("LOCAL_LLM_BASE_URL", "http://localhost:1234/v1")
        local_model_id = os.getenv("LOCAL_LLM_MODEL_ID", "local-model")
        primary_model = OpenAIChat(id=local_model_id, base_url=base_url, api_key="not-needed", temperature=0.3)
        secondary_model = OpenAIChat(id=local_model_id, base_url=base_url, api_key="not-needed", temperature=0.1)
        model_zero = OpenAIChat(id=local_model_id, base_url=base_url, api_key="not-needed", temperature=0.0)
        return primary_model, secondary_model, model_zero

    else:
        from agno.models.google import Gemini
        primary_model = Gemini(id="gemini-2.0-flash", temperature=0.3)
        secondary_model = Gemini(id="gemini-2.0-flash", temperature=0.1)
        model_zero = Gemini(id="gemini-2.0-flash", temperature=0.0)
        return primary_model, secondary_model, model_zero

model, model2, model_zero = get_configured_models()
