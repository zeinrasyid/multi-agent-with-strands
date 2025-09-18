from strands import Agent
# from strands.session import S3SessionManager
from shared.utils_tools import load_instruction, google_search, current_time, session_manager, conv_manager
from shared.utils_models import bedrock_model, openai_model, ollama_model, load_configs
config = load_configs('config.yaml')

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

def web_agent(session_id:str) -> Agent:
    """
    Create an agent specialized in searching through google.
    """

    return Agent(
        agent_id="web_agent",
        model=bedrock_model(model_id=config["models"]["bedrock"]["amazon"]["nova_pro"]),
        session_manager=session_manager(session_id=session_id),
        system_prompt=(load_instruction("web.txt")),
        tools=[google_search],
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
        tools=[current_time]
    )





def dummy_agent() -> Agent:
    """
    dummy agent from ollama to chat from whatsapp.
    """
    return Agent(
        agent_id="dummy_agent",
        # model=ollama_model(model_id=config["models"]["ollama"]["qwen"]["v3"]),
        model=bedrock_model(model_id=config["models"]["bedrock"]["amazon"]["nova_pro"]),
        # session_manager=sm,
        system_prompt=("you are an agent that response user's question.")
        # tools=[current_time]
    )