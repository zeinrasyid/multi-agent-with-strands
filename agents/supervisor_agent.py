from strands import Agent
# from strands.session import S3SessionManager
from shared.utils_tools import current_time, load_instruction
from shared.utils_models import openai_model, ollama_model

def build_supervisor_agent() -> Agent:
    """
    Create an agent specialized in answering time/date questions.
    """
    return Agent(
        agent_id="supervisor",
        model=openai_model(),
        # session_manager=sm,
        system_prompt=(load_instruction("supervisor.txt")),
        tools=[current_time]
    )