from agents.agents import (
    Agent, config, bedrock_model, load_instruction, create_agent,
    web_agent, time_agent, modality_agent, openai_model
)
from shared.utils_tools import (
    session_manager, conv_manager, image_generation, audio_generation,
    get_current_datetime,google_search
)
from string import Template

def orchestration_agent(session_id:str,multimodal:bool = False) -> Agent:

    if multimodal:
        model_id = config["models"]["bedrock"]["anthropic"]["3.7_sonnet"]
    else:
        model_id = config["models"]["bedrock"]["anthropic"]["3.5_haiku"]
    return Agent(
        agent_id="Kaia",
        model=bedrock_model(model_id=model_id),
        session_manager=session_manager(session_id=session_id),
        system_prompt=(Template(load_instruction("orchestrator.txt")).substitute(username=session_id)),
        tools=[web_agent,time_agent,modality_agent],
        conversation_manager=conv_manager()
    )

# def orchestrator() -> Agent:


# def dummy_agent(session_id:str,model_id:str) -> Agent:
#     return Agent(
#         agent_id="Ares",
#         model=openai_model(model_id=model_id),
#         session_manager=session_manager(session_id=session_id),
#         system_prompt=(load_instruction("test_one_agent.txt")),
#         tools=[get_current_datetime,google_search],
#         conversation_manager=conv_manager()
#     )