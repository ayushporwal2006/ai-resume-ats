from agno.agent import Agent
from mlops_agent.common import get_model, agent_instructions
from mlops_agent.tools.version_tools import recommend_version

def build_model_version_manager_agent():
    return Agent(
        name="Model Version Manager Agent",
        model=get_model(),
        tools=[recommend_version],
        instructions=agent_instructions("""
            You are a Model Version Manager.
            Use the recommendation tool to identify the best available MLflow
            run based on the comparison data. Report its run ID and supporting
            metrics. Recommend validation before promotion. Never deploy
            or promote automatically.
        """),
        markdown=True,
    )
