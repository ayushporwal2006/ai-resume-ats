import pandas as pd
import streamlit as st

from frontend.services.api_client import run_mlops_evaluation


def render():
    st.title("MLOps Evaluation")
    st.markdown(
        "Evaluate the ATS matching model using the labeled MLOps test dataset "
        "and optionally record the run in MLflow."
    )

    if not st.session_state.access_token:
        st.warning("Sign in to run the MLOps evaluation.")
        return

    if st.button("Run evaluation", type="primary", use_container_width=True):
        with st.spinner("Evaluating the ATS model..."):
            try:
                result = run_mlops_evaluation(st.session_state.access_token)
                st.session_state.mlops_result = result
            except Exception as exc:
                st.error(f"Evaluation failed: {exc}")

    result = st.session_state.get("mlops_result")
    if not result:
        return

    metrics = result.get("model_evaluation", {})
    if metrics:
        cols = st.columns(4)
        cols[0].metric("Precision@5", metrics.get("precision_at_5", 0))
        cols[1].metric("Recall@5", metrics.get("recall_at_5", 0))
        cols[2].metric("MRR", metrics.get("mrr", 0))
        cols[3].metric("Avg latency", f"{metrics.get('avg_latency_ms', 0)} ms")

        st.dataframe(
            pd.DataFrame([{
                "Evaluated job groups": metrics.get("evaluated_job_groups", 0),
                "Evaluated resumes": metrics.get("evaluated_resume_count", 0),
            }]),
            use_container_width=True,
            hide_index=True,
        )

    tracking = result.get("mlflow_tracking", {})
    st.subheader("MLflow tracking")
    if tracking.get("status") == "logged":
        st.success(f"Logged run {tracking.get('run_id')}")
        st.caption(f"Experiment ID: {tracking.get('experiment_id')}")
    elif tracking.get("status") == "unavailable":
        st.warning("MLflow is not reachable.")
        st.code(tracking.get("detail", ""))
    else:
        st.info(tracking.get("detail", "MLflow logging is not enabled."))
