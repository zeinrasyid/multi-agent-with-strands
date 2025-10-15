from strands import Agent, tool
from shared.utils_tools import (
    load_instruction, session_manager, conversation_manager, custom_retrieve,
    image_generation, audio_generation, google_search, get_current_datetime
)
from shared.utils_models import bedrock_model, openai_model, ollama_model
from shared._helper import load_configs, logger, sanitize_response
# from botocore.exceptions import ClientError
from typing import List, Literal, Any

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


def create_agent(
    agent_name:str, provider:Literal['bedrock', 'ollama', 'openai'],
    model_id:str, session_id:str, instruction_file_path:str, tools:List, con_manager:Any = None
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
        session_manager=session_manager(session_id=session_id),
        system_prompt=(load_instruction(instruction_file_path)),
        conversation_manager=con_manager,
        tools=tools
    )

@tool
def web_agent(query:str,session_id:str) -> str:
    logger.info('Route to web search specialist')
    try:
        agent = create_agent(
            agent_name='Thena', provider='bedrock',
            model_id=config["models"]["bedrock"]["amazon"]["nova_pro"],
            session_id=session_id,
            instruction_file_path='web_search.txt',
            tools=[google_search]
        )
        response = agent(query)
        msg = sanitize_response(response=response,supervisor=False)
    except Exception as e:
        msg = f'Gagal memanggil Agent. Error: {e}'
        logger.error(msg)
    return msg

@tool
def time_agent(query:str,session_id:str) -> str:
    logger.info('Route to time specialist')
    try:
        agent = create_agent(
            agent_name='Aion', provider='bedrock',
            # model_id=config["models"]["ollama"]["llama"]["v3.2"],
            model_id=config["models"]["bedrock"]["amazon"]["nova_lite"],
            session_id=session_id,
            instruction_file_path='time.txt',
            tools=[get_current_datetime]
        )
        response = agent(query)
        msg = sanitize_response(response=response,supervisor=False)
    except Exception as e:
        msg = f'Gagal memanggil Agent. Error: {e}'
        logger.error(msg)
    return msg

@tool
def modality_agent(query:str,session_id:str) -> str:
    logger.info('Route to modality specialist')
    structured_query = f"Here is the query: '{query}' and the session_id: '{session_id}'"
    try:
        agent = create_agent(
            agent_name='Apolo', provider='bedrock',
            # model_id=config["models"]["openai"]["gpt-4o-mini"],
            model_id=config["models"]["bedrock"]["amazon"]["nova_pro"],
            session_id=session_id,
            instruction_file_path='modality_manager.txt',
            tools=[image_generation,audio_generation]
        )
        response = agent(structured_query)
        msg = sanitize_response(response=response,supervisor=False)
    except Exception as e:
        msg = f'Gagal memanggil Agent. Error: {e}'
        logger.error(msg)
    return msg