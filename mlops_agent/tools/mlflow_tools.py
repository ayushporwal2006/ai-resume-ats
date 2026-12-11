import json
import os
import mlflow

TRACKING_URI = os.getenv("MLFLOW_TRACKING_URI", "sqlite:///mlflow.db")
EXPERIMENT_NAME = os.getenv("MLFLOW_EXPERIMENT_NAME", "AI-Resume-ATS-MLOps")

def log_evaluation_to_mlflow(metrics_json: str, model_name: str = "all-MiniLM-L6-v2") -> dict:
    """Log evaluation metrics and metadata to MLflow; metrics_json must be JSON."""
    mlflow.set_tracking_uri(TRACKING_URI)
    mlflow.set_experiment(EXPERIMENT_NAME)
    metrics = json.loads(metrics_json)
    with mlflow.start_run(run_name="ATS_Model_Evaluation") as run:
        mlflow.log_param("model_name", model_name)
        mlflow.log_param("evaluation_dataset", "test_dataset.csv")
        numeric_metrics = {
            key: float(value) for key, value in metrics.items()
            if isinstance(value, (int, float))
        }
        mlflow.log_metrics(numeric_metrics)
        mlflow.set_tag("project", "AI Resume ATS")
        mlflow.set_tag("pipeline_type", "MLOps Evaluation")
        return {
            "run_id": run.info.run_id,
            "experiment_id": run.info.experiment_id,
            "metrics": metrics
        }

def get_experiment_comparison() -> dict:
    """Fetch the latest experiment runs for comparison."""
    mlflow.set_tracking_uri(TRACKING_URI)
    mlflow.set_experiment(EXPERIMENT_NAME)
    experiment = mlflow.get_experiment_by_name(EXPERIMENT_NAME)
    if experiment is None:
        return {"status": "no_experiment_found", "runs": []}

    runs = mlflow.search_runs(
        experiment_ids=[experiment.experiment_id],
        order_by=["attributes.start_time DESC"],
        max_results=20
    )
    if runs.empty:
        return {"status": "no_runs_found", "runs": []}

    columns = [
        "run_id", "metrics.precision_at_5", "metrics.recall_at_5",
        "metrics.mrr", "metrics.avg_latency_ms"
    ]
    available = [col for col in columns if col in runs.columns]
    return {"status": "ok", "runs": runs[available].to_dict(orient="records")}
