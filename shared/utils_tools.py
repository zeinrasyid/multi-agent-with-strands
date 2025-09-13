from strands import tool
from strands_tools import current_time
from datetime import datetime
import os, json, requests
from typing import Any, List, Tuple, Dict, Literal
# from zoneinfo import ZoneInfo
from dotenv import load_dotenv

load_dotenv()

# @tool(name='get_datetime',description='tool to get current with format -> day_name, YYYY-MM-DD HH:MM:SS')
# def get_datetime() -> str:
#     return datetime.now().strftime('%A, %d-%m-%Y %H:%M:%S')

# @tool
# def current_time(tz: str = "Asia/Jakarta") -> str:
#     """
#     Return the current time in ISO 8601 format for the given IANA timezone.
#     """
#     return datetime.now(ZoneInfo(tz)).isoformat(timespec="seconds")

# @tool
# def google_search(search_query: str, target_website: str = "") -> str:
#     """
#     This tool performs a Google search using the Serper API.
#     For targeted news, like 'what are the latest news in Austria' or similar.

#     Args:
#         search_query (str): The query to search for.
#         target_website (str, optional): If provided, restricts the search to this website.
#     Returns:
#         str: The JSON response from the Serper API containing search results.
#     """
#     if not os.getenv("SERPER_API_KEY"):
#         raise ValueError(
#             "SERPER_API_KEY is not set. Please set the environment variable."
#         )
#     if not search_query:
#         raise ValueError("Search query cannot be empty.")

#     if target_website:
#         search_query += f" site:{target_website}"

#     conn = http.client.HTTPSConnection("google.serper.dev")
#     payload = json.dumps({"q": search_query})
#     headers = {"X-API-KEY": SERPER_API_KEY, "Content-Type": "application/json"}
#     search_type = "news"  # "news", "search",

#     try:
#         conn.request("POST", f"/{search_type}", payload, headers)
#         response = conn.getresponse()
#         response_data = response.read().decode("utf-8")
#         return response_data
#     except http.client.HTTPException as e:
#         logger.error(
#             f"Failed to retrieve search results from Serper API, error: {e.code}"
#         )

#     return ""

def extract_search_results(response_data: str) -> List:
    """
    Extract search results from the Serper API response.
    """
    response = json.loads(response_data)
    refereces = []
    for i in range(len(response['organic'])):
        refereces.append(response['organic'][i]['link'])
    return refereces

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
    # response_data = response.read().decode("utf-8")
    # # response = json.loads(response.text)
    # refereces = []
    # for i in range(len(response['organic'])):
    #     refereces.append(response['organic'][i]['link'])

    # return response.text

# =================== Instructions ===================
def load_instruction(file_name: str, base_dir: str = "instructions") -> str:
    """
    Load instruction text from a file inside the instructions directory.
    """
    file_path = os.path.join(base_dir, file_name)
    with open(file_path, "r", encoding="utf-8") as f:
        return f.read()