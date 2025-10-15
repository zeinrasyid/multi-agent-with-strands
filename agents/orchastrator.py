from agents.agents import (
    Agent, config, bedrock_model, load_instruction,
    session_manager, conversation_manager,
    web_agent, time_agent, modality_agent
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
        conversation_manager=conversation_manager()
    )