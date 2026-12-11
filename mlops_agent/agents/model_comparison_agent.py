from agno.agent import Agent
from mlops_agent.common import get_model, agent_instructions
from mlops_agent.tools.mlflow_tools import get_experiment_comparison

def build_model_comparison_agent():
    return Agent(
        name="Model Comparison Agent",
        model=get_model(),
        tools=[get_experiment_comparison],
        instructions=agent_instructions("""
            You are a Model Comparison Agent.
            Retrieve MLflow runs using the tool. Compare Recall@5, MRR,
            Precision@5 and latency. Explain metric trade-offs using only
            returned values. If no runs are available, state that clearly.
        """),
        markdown=True,
    )
