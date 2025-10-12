from strands import Agent, tool
from shared.utils_tools import (
    load_instruction, google_search, session_manager,
    conv_manager, get_current_datetime, custom_retrieve,
    generate_image, invoke_TTS
)
from shared.utils_models import bedrock_model, openai_model, ollama_model
from shared._helper import load_configs, logger, sanitize_response_v2
from botocore.exceptions import ClientError
from string import Template
from typing import List, Literal

config = load_configs('config.yaml')

# def call_with_fallback(prompt: str):
#     try:
#         # Try primary FM
#         agent = Agent(model=fm_a)
#         return agent(prompt)
#     except ClientError as e:
#         if e.response["Error"]["Code"] in ["ThrottlingException", "TooManyRequestsException"]:
#             print("FM_A throttled — switching to FM_B")
#             agent = Agent(model=fm_b)
#             return agent(prompt)
#         else:
#             raise  # re-raise other errors

def supervisor_agent(session_id:str, username:str, multimodal:bool = False) -> Agent:

    if multimodal:
        model_id = config["models"]["bedrock"]["anthropic"]["3.7_sonnet"]
    else:
        model_id = config["models"]["bedrock"]["anthropic"]["3.5_haiku"]
    return Agent(
        agent_id="supervisor_agent",
        model=bedrock_model(model_id=model_id),
        session_manager=session_manager(session_id=session_id),
        system_prompt=(Template(load_instruction("supervisor.txt")).substitute(username=username)),
        tools=[web_agent,time_agent,generate_image,invoke_TTS],
        conversation_manager=conv_manager()
    )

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

@tool
def web_agent(query:str) -> str:
    logger.info('Route to google_specialist')
    try:
        agent = create_specialized_agent(
            agent_name='web_agent', provider='bedrock',
            model_id=config["models"]["bedrock"]["amazon"]["nova_pro"],
            instruction_file_path='web.txt',
            tools=[google_search]
        )
        response = agent(query)
        clean = sanitize_response_v2(response=response,supervisor=False)
    except Exception as e:
        ValueError(f'Gagal memanggil Agent. Error: {e}')
    return clean

@tool
def time_agent(query:str) -> str:
    logger.info('Route to time_specialist')
    try:
        agent = create_specialized_agent(
            agent_name='time_agent', provider='ollama',
            model_id=config["models"]["ollama"]["qwen"]["v3"],
            instruction_file_path='time.txt',
            tools=[get_current_datetime]
        )
        response = agent(query)
        clean = sanitize_response_v2(response=response,supervisor=False)
    except Exception as e:
        ValueError(f'Gagal memanggil Agent. Error: {e}')
    return clean

# ======================================================================================================================

def one_agent(session_id:str, username:str) -> Agent:
    """
    Create an agent specialized in searching through google.
    """

    return Agent(
        agent_id="web_agent",
        model=bedrock_model(model_id=config["models"]["bedrock"]["amazon"]["nova_pro"]),
        session_manager=session_manager(session_id=session_id),
        system_prompt=(Template(load_instruction("one_agent.txt")).substitute(username=username)),
        tools=[google_search,get_current_datetime,custom_retrieve],
        conversation_manager=conv_manager()
    )

def dummy_agent() -> Agent:
    """
    dummy agent from ollama to chat from whatsapp.
    """
    return Agent(
        agent_id="dummy_agent",
        # model=ollama_model(model_id=config["models"]["ollama"]["qwen"]["v3"]),
        # model=openai_model(model_id=config["models"]["openai"]["gpt4o"]),
        model=bedrock_model(model_id=config["models"]["bedrock"]["anthropic"]["3_haiku"]),
        # session_manager=sm,
        system_prompt=("you are an agent that response user's question.")
        # tools=[current_time]
    )