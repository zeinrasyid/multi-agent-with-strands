# Telegram's Assistant - Strands Multi-Agent Example

This repo demonstrates how to implement a multi-agent architecture using [Strands Agents](https://strandsagents.com/latest/), where a [supervisor or orchestrator](https://github.com/zeinrasyid/multi-agent-with-strands/blob/main/agents/orchastrator.py) coordinates [specialized agents](https://github.com/zeinrasyid/multi-agent-with-strands/blob/main/agents/agents.py) to work together. This technique is known as _Agent-as-tool_ because we wrap the specialized agents into tools for the orchastrator.

## Tools Used Overview

These are the tools we will use in this case:

1. `google_search`: Find external information from google_search API using [SERPER](https://serper.dev/).

2. `get_current_datetime`: Get current date and time, formatted as '%A, %d %B %Y %H:%M:%S'.

3. `invoke_TTS`: Convert agent response (text) to Indonesian speech/audio when user asks to be replied by audio. Use model from [Prosa AI](https://prosa.ai/).

4. `image_generation`: Generate image using Stability.ai model.


## Architecture Diagram

<img width="839" height="580" alt="image" src="https://github.com/user-attachments/assets/9447974b-e74a-4292-86cd-165c58a97e65" />


## How It Works

Let's break down how this system works from tool to supervisor.

### 1. Tool Creation
There are three approaches to define tool in strands, in this repo we will use `@tool` decorator to transform our regular python function into tool. We create the `google_search` function and define the name of tool, description, and inputSchema.

```python
@tool(
    name='google_search', description='tool to search in google using serper api',
    inputSchema={
        "json": {
            "type": "object",
            "properties": {
                "search_query": {
                    "type": "string",
                    "description": "The query to search for."
                },
                "type_search": {
                    "type": "string",
                    "enum": ["news", "places", "search"],
                    "description": "If not provided, use 'search'."
                },
                "target_website": {
                    "type": "string",
                    "description": "If provided, restricts the search to this website."
                },
                "exclude_website": {
                    "type": "string",
                    "description": "If provided, excludes the search to this website."
                },
                "country": {
                    "type": "string",
                    "description": "Country code from ISO 3166-1 alpha-2, If provided, search from specific country."
                }
            },
            "required": ["search_query"]
        }
    }
)
def google_search(
    search_query: str, type_search: Literal["news", "places", "search"] = "search",
    target_website: str = "", exclude_website: str = "",
    country: str = "id"
) -> str:
    """
    This tool performs a Google search using the Serper API.
    For news, like 'what is the latest news in Indonesia?' or similar.
    For places, like 'where is the nearest coffe shop from rawa buntu, BSD?' or similar.
    For general search, like 'who invented a lamp?' or similar.

    Args:
        search_query (str): The query to search for.
        type_search (Literal["news", "places", "search"] , Optional): Must be 'search', 'news', or 'places'. If not provided, use 'search'.
        target_website (str, optional): If provided, restricts the search to this website.
        exclude_website (str, optional): If provided, excludes the search to this website.
        country (str, optional): Country code from ISO 3166-1 alpha-2, If provided, search from specific country.
    Returns:
        str: The JSON response from the Serper API containing search results.
    """
    SERPER_API_KEY = os.getenv("SERPER_API_KEY")
    if not SERPER_API_KEY:
        raise ValueError(
            "SERPER_API_KEY is not set. Please set the environment variable."
        )
    if not search_query:
        raise ValueError("Search query cannot be empty.")

    if target_website:
        search_query += f" site:{target_website}"

    if exclude_website:
        search_query += f" -site:{exclude_website}"

    url = f"https://google.serper.dev/{type_search}"
    payload = json.dumps({
        "q": search_query,
        "gl": country.lower(),
        "hl": "id" # -> specify bahasa indo
    })
    headers = {
        'X-API-KEY': SERPER_API_KEY,
        'Content-Type': 'application/json'
    }
    response = requests.request("POST", url, headers=headers, data=payload)
    return response.text
```
