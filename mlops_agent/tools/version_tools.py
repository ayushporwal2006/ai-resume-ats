import json

def recommend_version(comparison_json: str) -> dict:
    """
    Recommend an experiment run using Recall@5 then MRR, with latency
    as a tie-breaker. This only recommends; it does not deploy.
    """
    payload = json.loads(comparison_json)
    runs = payload.get("runs", []) if isinstance(payload, dict) else payload
    if not runs:
        return {
            "status": "no_runs_available",
            "recommendation": "Run evaluation and MLflow tracking first."
        }

    def value(run, key, default=0.0):
        raw = run.get(key, default)
        return float(raw) if raw is not None else float(default)

    best = max(
        runs,
        key=lambda run: (
            value(run, "metrics.recall_at_5"),
            value(run, "metrics.mrr"),
            -value(run, "metrics.avg_latency_ms", float("inf"))
        )
    )
    return {
        "status": "recommendation_generated",
        "recommended_run_id": best.get("run_id"),
        "recall_at_5": best.get("metrics.recall_at_5"),
        "mrr": best.get("metrics.mrr"),
        "avg_latency_ms": best.get("metrics.avg_latency_ms"),
        "action": "Validate before promotion; no deployment was performed."
    }
