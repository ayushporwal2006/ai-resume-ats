from agno.agent import Agent
from mlops_agent.common import get_model, agent_instructions
from mlops_agent.tools.pipeline_tools import inspect_pipeline

def build_pipeline_inspector_agent():
    return Agent(
        name="Pipeline Inspector Agent",
        model=get_model(),
        tools=[inspect_pipeline],
        instructions=agent_instructions("""
            You are an MLOps Pipeline Inspector.
            Use inspect_pipeline to check the expected project components.
            Summarize found and missing components. Do not assume a component
            exists unless the tool output confirms it. Mark unverified items.
        """),
        markdown=True,
    )
