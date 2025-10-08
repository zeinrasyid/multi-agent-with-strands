from strands import Agent

def supervisor_agent() -> Agent:
    """
    Create a supervisor agent that orchestrates, breaks down complex question, and routes it to specialized agent.
    """
    return Agent(
        agent_id="supervisor_agent",
        model=bedrock_model(model_id=config["models"]["bedrock"]["anthropic"]["3_haiku"]),
        # session_manager=sm,
        system_prompt=(load_instruction("supervisor.txt")),
        tools=[]
    )