from strands import Agent
from shared.utils_tools import (
    load_instruction, google_search, session_manager,
    conv_manager, get_datetime, custom_retrieve
)
from shared.utils_models import bedrock_model, openai_model, ollama_model
from shared._helper import load_configs
from botocore.exceptions import ClientError
from string import Template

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

def supervisor_agent() -> Agent:
    """
    Create a supervisor agent that orchestrates, breaks down complex question, and routes it to specialized agent.
    """
    return Agent(
        agent_id="supervisor_agent",
        model=bedrock_model(model_id=config["models"]["bedrock"]["anthropic"]["3_haiku"]),
        # session_manager=sm,
        system_prompt=(load_instruction("supervisor.txt")),
        # tools=[] -> nanti isinya agents
    )

def web_agent(session_id:str, username:str) -> Agent:
    """
    Create an agent specialized in searching through google.
    """

    return Agent(
        agent_id="web_agent",
        model=bedrock_model(model_id=config["models"]["bedrock"]["anthropic"]["3.5_sonnet"]),
        session_manager=session_manager(session_id=session_id),
        system_prompt=(Template(load_instruction("web.txt")).substitute(username=username)),
        tools=[google_search,get_datetime,custom_retrieve],
        conversation_manager=conv_manager()
    )

def time_agent() -> Agent:
    """
    Create an agent specialized in in answering datetime questions.
    """
    return Agent(
        agent_id="time_agent",
        model=ollama_model(model_id=config["models"]["ollama"]["qwen"]["v3"]),
        # session_manager=sm,
        system_prompt=(load_instruction("time.txt")),
        tools=[get_datetime]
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