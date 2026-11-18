import os
import requests
from agno.tools import tool
from loguru import logger
from config.logger import logger_hook

@tool(
    name="scrape_website",
    description="Scrape a website and return the text content.",
    tool_hooks=[logger_hook],
)
def scrape_website(url: str) -> str:
    """Scrape a website and return the content.

    Args:
        url (str): The URL of the website to scrape.

    Returns:
        str: The content of the website.
    """
    firecrawl_key = os.getenv("FIRECRAWL_API_KEY")
    if firecrawl_key and firecrawl_key != "FIRECRAWL_API_KEY":
        try:
            from firecrawl import FirecrawlApp
            app = FirecrawlApp(api_key=firecrawl_key)
            scrape_status = app.scrape_url(
                url,
                formats=["markdown"],
                wait_for=10000,
                timeout=30000,
            )
            return getattr(scrape_status, "markdown", str(scrape_status))
        except Exception as e:
            logger.warning(f"Firecrawl scrape failed, falling back to simple HTTP: {e}")

    try:
        headers = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64)"}
        resp = requests.get(url, headers=headers, timeout=10)
        return resp.text[:4000]
    except Exception as e:
        logger.error(f"Failed to scrape {url}: {e}")
        return f"Could not retrieve content for {url}."

