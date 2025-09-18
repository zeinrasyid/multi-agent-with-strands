from agents.agents import dummy_agent, web_agent
from shared.utils_models import sanitize_response

# agent1 = build_supervisor_agent()
# agent1("jika ini hari kamis, besok hari apa?")

# agent2 = web_agent("zein-1")
# agent2("hi aku zein, kamu siapa?")
# print(" ")
# print(agent2.messages)

# agent3 = dummy_agent()
# resp = agent3("hi apakah sudah ready?")
# result = sanitize_response(resp)
# print(f"\n=======\n{result}")



import re

# Example input string
input_string = "This is a test <think> some text </think> and another <learning> text </learning>."

# Regex pattern to match anything between <...> and </...>
pattern = r'</?[\w]+>.*?</?[\w]+>'

# Replace matched patterns with an empty string
cleaned_string = re.sub(pattern, '', input_string)

print(cleaned_string.strip())








# from shared.utils_tools import get_datetime
# from shared.utils_tools import current_time
# a = get_datetime()
# print(f'{type(a)}')
# a = current_time
# print(a)

# import os
# from datetime import datetime
# from datetime import timezone as tz
# from typing import Any
# from zoneinfo import ZoneInfo


# def current_time(timezone: str = '') -> str:
#     """
#     Get the current time in ISO 8601 format.

#     This tool returns the current date and time in ISO 8601 format (e.g., 2023-04-15T14:32:16.123456+00:00)
#     for the specified timezone. If no timezone is provided, the value from the DEFAULT_TIMEZONE
#     environment variable is used (defaults to 'UTC' if not set).

#     Args:
#         timezone (str, optional): The timezone to use (e.g., 'UTC', 'US/Pacific', 'Europe/London', 'Asia/Tokyo').
#             Defaults to environment variable DEFAULT_TIMEZONE ('UTC' if not set).

#     Returns:
#         str: The current time in ISO 8601 format.

#     Raises:
#         ValueError: If an invalid timezone is provided.

#     Examples:
#         >>> current_time()  # Returns current time in default timezone (from DEFAULT_TIMEZONE or UTC)
#         '2023-04-15T14:32:16.123456+00:00'

#         >>> current_time(timezone="US/Pacific")  # Returns current time in Pacific timezone
#         '2023-04-15T07:32:16.123456-07:00'
#     """
#     # Get environment variables at runtime
#     default_timezone = os.getenv("DEFAULT_TIMEZONE", "UTC")

#     # Use provided timezone or fall back to default
#     timezone = timezone or default_timezone

#     try:
#         if timezone.upper() == "UTC":
#             timezone_obj: Any = tz.utc
#         else:
#             timezone_obj = ZoneInfo(timezone)

#         return datetime.now(timezone_obj).isoformat()
#     except Exception as e:
#         raise ValueError(f"Error getting current time: {str(e)}") from e
    

# print(current_time())


# import json
# from shared.utils_tools import google_search
# a = json.loads(google_search("siapa menteri kuangan indonesia terbaru?"))
# print(a.keys())