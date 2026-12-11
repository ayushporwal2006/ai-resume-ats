from agno.agent import Agent
from mlops_agent.common import get_model, agent_instructions
from mlops_agent.tools.evaluation_tools import evaluate_ats_model

def build_model_evaluation_agent():
    return Agent(
        name="Model Evaluation Agent",
        model=get_model(),
        tools=[evaluate_ats_model],
        instructions=agent_instructions("""
            You are an ML Model Evaluation Agent.
            Evaluate the ATS matching model on the supplied labeled dataset.
            Report actual Precision@5, Recall@5, MRR, mean inference latency,
            dataset size and job group count. Never invent metrics. Explain
            that evaluation requires labeled relevance examples.
        """),
        markdown=True,
    )
