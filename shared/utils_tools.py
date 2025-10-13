import os, json, requests, boto3, base64
from strands import tool
from strands.session.file_session_manager import FileSessionManager
from strands.agent.conversation_manager import SummarizingConversationManager
from datetime import datetime
from random import choice
from typing import List, Literal
from dotenv import load_dotenv
from uuid import uuid4

load_dotenv()

@tool(
    name='get_current_datetime',
    description="tool that returns a sentence with the current date and time, formatted as '%A, %d %B %Y %H:%M:%S'"
)
def get_current_datetime() -> str:
    now = datetime.now().strftime('%A, %d %B %Y %H:%M:%S')
    return f'today is {now}'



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


@tool(
    name='custom_retrieve', description='tool to retrieve information from knowledge base.',
    inputSchema={
        "json": {
            "type": "object",
            "properties": {
                "query": {
                    "type": "string",
                    "description": "The query to search in knowledge base."
                }
            },
            "required": ["query"]
        }
    }
)
def custom_retrieve(query: str) -> str:
    bedrock_agent = boto3.client('bedrock-agent-runtime', region_name=os.getenv("AWS_REGION"))
    response = bedrock_agent.retrieve(
        knowledgeBaseId=os.getenv("KB_ID"),
        retrievalQuery={'text': query}
    )
    
    # Process and return the retrieved results
    results = []
    for result in response.get('retrievalResults', []):
        results.append(result['content']['text'])
    
    return '\n\n'.join(results)


@tool(
    name='image_generation', description='tool to generate image from prompt.',
    inputSchema={
        "json": {
            "type": "object",
            "properties": {
                "session_id": {
                    "type": "string",
                    "description": "session_id is the username that requests image generation. the unique filename will use uuid."
                },
                "prompt": {
                    "type": "string",
                    "description": "The prompt for image generation."
                },
                "negative_prompt": {
                    "type": "string",
                    "description": "The negative prompt for image generation."
                },
                # "style_present": {
                #     "type": "string",
                #     "enum": [
                #         "3d-model", "analog-film anime", "cinematic", "comic-book",
                #         "digital-art", "enhance", "fantasy-art", "isometric", "line-art",
                #         "low-poly", "modeling-compound", "neon-punk", "origami",
                #         "photographic", "pixel-art", "tile-texture", ""
                #     ],
                #     "description": "Style preset for image generation."
                # }
            },
            "required": ["session_id","prompt"]
        }
    }
)
def image_generation(
    session_id:str, prompt:str, negative_prompt:str = '',
    # style_present: Literal[
    #     '3d-model', 'analog-film anime', 'cinematic', 'comic-book',
    #     'digital-art', 'enhance', 'fantasy-art', 'isometric', 'line-art',
    #     'low-poly', 'modeling-compound', 'neon-punk', 'origami',
    #     'photographic', 'pixel-art', 'tile-texture', ''
    # ] = ''
) -> str:

    bedrock = boto3.client(
        'bedrock-runtime', region_name="us-west-2",
        aws_access_key_id=os.getenv("AWS_ACCESS_KEY_ID"),
        aws_secret_access_key=os.getenv("AWS_SECRET_ACCESS_KEY")
    )
    # Model ID for Stable Image Ultra
    model_id = "stability.stable-image-ultra-v1:1"
    # model_id = "stability.stable-image-core-v1:1"
    # model_id = "stability.sd3-5-large-v1:0"

    body = {
        "prompt": prompt,
        "mode": "text-to-image",
        "output_format": "png",
    }
    if negative_prompt:
        body["negative_prompt"] = negative_prompt
    # if style_present:
    #     body["style_preset"] = style_present

    try:
        response = bedrock.invoke_model(
            modelId=model_id,
            body=json.dumps(body),
            contentType="application/json",
            accept="application/json"
        )
        result = json.loads(response["body"].read())
        b64_data = result["images"][0]
        image_bytes = base64.b64decode(b64_data)
        # save png
        filename = f'images/{session_id}/output_{uuid4()}.png'
        os.makedirs(os.path.dirname(filename), exist_ok=True)
        with open(filename, "wb") as f:
            f.write(image_bytes)
        # return image_bytes
        return filename

    except Exception as e:
        raise ValueError(f"Failed to generate image. error: {e}. Please try again.")


@tool(
    name='audio_generation', description='tool to convert text to speech.',
    inputSchema={
        "json": {
            "type": "object",
            "properties": {
                "text": {
                    "text": "string",
                    "description": "The text to convert to speech."
                },
                "gender": {
                    "type": "string",
                    "enum": ["male", "female"],
                    "description": "the gender of speech that will be generated."
                },
                "sync": {
                    "type": "boolean",
                    "description": "Indicates whether the API request should be processed synchronously (true) or asynchronously (false). Defaul set to False"
                }
            },
            "required": ["text"]
        }
    }
)
def audio_generation(
    text: str, gender: Literal["male", "female"] = "female",
    sync:bool = False
) -> str:

    voices = {
        "male": [
        "tts-dimas-formal", "tts-dimas-expressive", "tts-dimas-storyteller",
        "tts-ghifari-professional", "tts-abimana-narrator",
        ],
        "female": [
            "tts-ocha-gentle", "tts-kinanti-gentle", "tts-dini-soft"
        ]
    }
    if gender == 'female':
        model = choice(voices["female"])
    else:
        model = choice(voices["male"])

    url = "https://api.prosa.ai/v2/speech/tts"
    api_key = os.getenv("PROSA_API")
    payload = {
        "config": {
            "model": model,
            "wait": sync,
            "audio_format": "opus"
        },
        "request": {
            "text": text
        }
    }
    try:
        response = requests.post(url, json=payload, headers={
            "x-api-key": api_key
        })
        job = response.json()
        job_id = job["job_id"]
        return job_id
    except:
        return ''

# =================== Instructions ===================
def load_instruction(file_name: str, base_dir: str = "instructions") -> str:
    """
    Load instruction text from a file inside the instructions directory.
    """
    file_path = os.path.join(base_dir, file_name)
    with open(file_path, "r", encoding="utf-8") as f:
        return f.read()

def session_manager(session_id: str, storage_dir: str = "sessions") -> FileSessionManager:
    """
    Create or load a FileSessionManager for a given user/session ID.

    :param session_id: Unique session identifier (e.g. WhatsApp number).
    :param storage_dir: Base directory where sessions are stored.
    """
    if not session_id:
        raise ValueError("Session ID must not be null")

    # Ensure base storage directory exists
    if not os.path.exists(storage_dir):
        os.makedirs(storage_dir)
        print(f"Storage directory created: {storage_dir}")

    return FileSessionManager(
        session_id=f"{session_id}",  # optional prefix
        storage_dir=storage_dir
    )

def conv_manager() -> SummarizingConversationManager:
    """
    Create a SummarizingConversationManager with specific configurations.
    """
    return SummarizingConversationManager(
        summary_ratio=0.3,  # Summarize every 30% of the conversation
        preserve_recent_messages=20  # Preserve the last 20 messages
    )