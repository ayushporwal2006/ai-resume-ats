import json
from mlops_agent.agents import (
    build_pipeline_inspector_agent,
    build_model_evaluation_agent,
    build_experiment_tracking_agent,
    build_model_comparison_agent,
    build_model_version_manager_agent,
)

def _content(response):
    return getattr(response, "content", response)

def run_complete_mlops_workflow(dataset_path="mlops_agent/evaluation/test_dataset.csv"):
    """
    Deterministic controller: runs each specialized Agno agent in sequence.
    Keeps step results together for the UI/report.
    """
    results = {}

    inspector = build_pipeline_inspector_agent()
    results["pipeline_inspection"] = _content(
        inspector.run("Inspect the AI Resume ATS project pipeline.")
    )

    evaluator = build_model_evaluation_agent()
    evaluation_response = evaluator.run(
        f"Evaluate the ATS model using dataset path: {dataset_path}"
    )
    results["model_evaluation"] = _content(evaluation_response)

    # Agent response content is often text. For robust production flow,
    # call the evaluation Python tool directly to obtain a structured dict
    # and pass its JSON string directly to MLflow. This skeleton retains
    # agent-by-agent execution and notes that extraction may be required.
    evaluation_text = str(results["model_evaluation"])

    tracker = build_experiment_tracking_agent()
    results["mlflow_tracking"] = _content(
        tracker.run(
            "Log the evaluation metrics below to MLflow. "
            "Extract the actual metrics from this evaluation result and call "
            "the tracking tool with valid JSON: " + evaluation_text
        )
    )

    comparator = build_model_comparison_agent()
    comparison_response = comparator.run(
        "Retrieve and compare available MLflow experiment runs."
    )
    results["model_comparison"] = _content(comparison_response)

    version_manager = build_model_version_manager_agent()
    results["version_recommendation"] = _content(
        version_manager.run(
            "Use this comparison result to recommend a version: "
            + str(results["model_comparison"])
        )
    )

    results["workflow_status"] = "completed"
    return results

if __name__ == "__main__":
    report = run_complete_mlops_workflow()
    print(json.dumps(report, indent=2, default=str))
