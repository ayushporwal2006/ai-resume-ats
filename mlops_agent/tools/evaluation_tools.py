import time
from pathlib import Path
import pandas as pd

# IMPORTANT: Connect this adapter to the real scoring function in your ATS repo.
from mlops_agent.ats_adapter import score_resume_jd

PROJECT_ROOT = Path(__file__).resolve().parents[2]

def evaluate_ats_model(dataset_path: str = "mlops_agent/evaluation/test_dataset.csv") -> dict:
    """
    Expected CSV columns:
    job_id,resume_text,job_description,relevance
    relevance: 1 means relevant, 0 means irrelevant.
    """
    path = Path(dataset_path)
    if not path.is_absolute():
        path = PROJECT_ROOT / path

    df = pd.read_csv(path)
    required = {"job_id", "resume_text", "job_description", "relevance"}
    missing = required - set(df.columns)
    if missing:
        raise ValueError(f"Dataset missing columns: {sorted(missing)}")

    precision_values, recall_values, reciprocal_ranks, latencies = [], [], [], []
    k = 5

    for _, group in df.groupby("job_id"):
        ranked = []
        for _, row in group.iterrows():
            started = time.perf_counter()
            score = score_resume_jd(str(row.resume_text), str(row.job_description))
            latencies.append((time.perf_counter() - started) * 1000)
            ranked.append({"score": float(score), "relevance": int(row.relevance)})

        ranked.sort(key=lambda x: x["score"], reverse=True)
        top = ranked[:k]
        relevant_total = sum(item["relevance"] for item in ranked)
        precision_values.append(
            sum(item["relevance"] for item in top) / len(top) if top else 0.0
        )
        recall_values.append(
            sum(item["relevance"] for item in top) / relevant_total
            if relevant_total else 0.0
        )
        rr = 0.0
        for rank, item in enumerate(top, start=1):
            if item["relevance"] == 1:
                rr = 1.0 / rank
                break
        reciprocal_ranks.append(rr)

    if not precision_values:
        raise ValueError("Evaluation dataset has no job groups.")

    return {
        "precision_at_5": round(sum(precision_values) / len(precision_values), 4),
        "recall_at_5": round(sum(recall_values) / len(recall_values), 4),
        "mrr": round(sum(reciprocal_ranks) / len(reciprocal_ranks), 4),
        "avg_latency_ms": round(sum(latencies) / len(latencies), 2) if latencies else 0,
        "evaluated_job_groups": len(precision_values),
        "evaluated_resume_count": len(df),
    }
