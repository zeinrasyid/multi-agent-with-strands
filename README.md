# Telegram Assistant (Kaia) - Agnostic Multi-Agent with Strands Agents

This repository demonstrates how to implement an agnostic multi-agent architecture using [Strands Agents](https://strandsagents.com/latest/), where a [supervisor or orchestrator](https://github.com/zeinrasyid/multi-agent-with-strands/blob/main/agents/orchastrator.py) coordinates [multiple specialized agents](https://github.com/zeinrasyid/multi-agent-with-strands/blob/main/agents/agents.py) to collaborate. This technique—known as **_Agent-as-Tool_**—wraps the specialized agents into tools for the orchastrator. The implementation showcases interoperability between Bedrock, OpenAI, and Ollama models.


## Tools Used Overview

These are the tools we will use in this case:

1. `google_search`: Find external information from google_search API using Serper.
1. `google_search`: Find external information from google_search API using Serper.

2. `get_current_datetime`: Get current date and time, formatted as '%A, %d %B %Y %H:%M:%S'.

3. `audio_generation`: Convert agent response (text) to Indonesian speech/audio when user asks to be replied by audio. Use model from Prosa AI.

4. `image_generation`: Generate image from text using Stability.ai model.


## Architecture Diagram

As we can see, Thene (Web Search Specialist) has google_search tool whilst Aion (Time Specialist) has get_current_datetime tool. Therefore, Kaia (the orchastrator) will have 2 specialists (Thene and Aion) and 2 tools (audio_generation and image_generation) as follows

<img width="839" height="585" alt="image" src="https://github.com/user-attachments/assets/be9e7cc6-39aa-449c-8070-70250269a5ea" />



## How It Works

Let's break down how this system works from tool to orchestrator.

### Prerequisite
Since we utilize the third party system, you need to:
- Get api key from [Serper](https://serper.dev/), [Prosa.ai](https://prosa.ai/), and [OpenAI](https://openai.com/api/). They provide a free trial.
- Get your AWS Access Key and Secret Key to use Bedrock models.
- Set up your [Ollama](https://ollama.com/) in your on-premises / local environtment. Ollama has many open-source models we can take advantage of.
- Set up your bot telegram via [`@BotFather`](https://telegram.me/BotFather).
- Put them all together in your `.env` file.
```
OPENAI_API_KEY=
SERPER_API_KEY=
PROSA_API=
AWS_ACCESS_KEY=
AWS_SECRET_KEY=
OLLAMA_HOST=
TELEGRAM_TOKEN=
```

### 1. Tool Creation (eg. google_seach)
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

### 2. Specialized Agent

For specialized agents, we create:
- Aion (Time Specialist) using Ollama model -> Llama 3.2
- Thene (Web Search Specialist) using OpenAI -> Gpt4o-mini

```python
def create_specialized_agent(
    agent_name:str, provider:Literal['bedrock', 'ollama', 'openai'],
    model_id:str, instruction_file_path:str, tools:List
) -> Agent:

    if provider == 'bedrock':
        model = bedrock_model(model_id=model_id)
    elif provider == 'ollama':
        model = ollama_model(model_id=model_id)
    else:
        model = openai_model(model_id=model_id)
    return Agent(
        agent_id=agent_name,
        model=model,
        system_prompt=(load_instruction(instruction_file_path)),
        tools=tools
    )
```

to transform this specialized agent into tool, we again utilize `@tool` decorator.
### 2. Specialized Agent

For specialized agents, we create:
- Aion (Time Specialist) using Ollama model -> Llama 3.2
- Thene (Web Search Specialist) using OpenAI -> Gpt4o-mini

```python
def create_specialized_agent(
    agent_name:str, provider:Literal['bedrock', 'ollama', 'openai'],
    model_id:str, instruction_file_path:str, tools:List
) -> Agent:

    if provider == 'bedrock':
        model = bedrock_model(model_id=model_id)
    elif provider == 'ollama':
        model = ollama_model(model_id=model_id)
    else:
        model = openai_model(model_id=model_id)
    return Agent(
        agent_id=agent_name,
        model=model,
        system_prompt=(load_instruction(instruction_file_path)),
        tools=tools
    )
```

to transform this specialized agent into tool, we again utilize `@tool` decorator.

```python
@tool
def web_agent(query:str) -> str:
    logger.info('Route to google_specialist')
    try:
        agent = create_specialized_agent(
            agent_name='Thene', provider='bedrock',
            model_id=config["models"]["openai"]["gpt4o"],
            instruction_file_path='web.txt',
            tools=[google_search]
        )
        response = agent(query)
        clean = sanitize_response(response=response,supervisor=False)
        response = agent(query)
        clean = sanitize_response(response=response,supervisor=False)
    except Exception as e:
        ValueError(f'Gagal memanggil Agent. Error: {e}')
    return clean
```

### 3. Orchestration Agent

For the ochestrator, we create:
- Kaia (Telegram orchestrator) using Bedrock -> Sonnet 3.7 or Haiku 3.5.

```python
def orchestration_agent(session_id:str, username:str, multimodal:bool = False) -> Agent:

    if multimodal:
        model_id = config["models"]["bedrock"]["anthropic"]["3.7_sonnet"]
    else:
        model_id = config["models"]["bedrock"]["anthropic"]["3.5_haiku"]
    return Agent(
        agent_id="Kaia",
        model=bedrock_model(model_id=model_id),
        session_manager=session_manager(session_id=session_id),
        system_prompt=(Template(load_instruction("orchestrator.txt")).substitute(username=username)),
        tools=[web_agent,time_agent,generate_image,invoke_TTS],
        conversation_manager=conv_manager()
    )
```

### 4. Telegram Pooling

Since this is exploration step, I just simply create [telegram pooling](https://github.com/zeinrasyid/multi-agent-with-strands/blob/main/app_telegram.py) to connect users' chat with Kaia (Telegram Orchestrator).
