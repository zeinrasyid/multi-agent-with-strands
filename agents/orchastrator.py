from agents.agents import (
    Agent, config, bedrock_model, load_instruction,
    web_agent,time_agent
)
from shared.utils_tools import (
    session_manager, conv_manager, generate_image, invoke_TTS
)
from string import Template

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