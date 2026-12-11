from agno.agent import Agent
from mlops_agent.common import get_model, agent_instructions
from mlops_agent.tools.mlflow_tools import log_evaluation_to_mlflow

def build_experiment_tracking_agent():
    return Agent(
        name="MLflow Experiment Tracking Agent",
        model=get_model(),
        tools=[log_evaluation_to_mlflow],
        instructions=agent_instructions("""
            You are an MLflow Experiment Tracking Agent.
            Log the supplied actual evaluation metrics with the tracking tool.
            Report the returned experiment ID and run ID. Do not claim logging
            succeeded unless the tool returns a successful result.
        """),
        markdown=True,
    )
