import pandas as pd
import streamlit as st

from frontend.services.api_client import inspect_mlops_pipeline, run_mlops_evaluation


def render():
    st.title("MLOps Evaluation")
    st.markdown(
        "Evaluate the ATS matching model using the labeled MLOps test dataset "
        "and optionally record the run in MLflow."
    )

    if not st.session_state.access_token:
        st.warning("Sign in to run MLOps tools.")
        return

    if st.button("Inspect pipeline", use_container_width=True):
        with st.spinner("Pipeline Inspector is checking ATS components..."):
            try:
                st.session_state.pipeline_inspection = inspect_mlops_pipeline(
                    st.session_state.access_token
                )
            except Exception as exc:
                st.error(f"Pipeline inspection failed: {exc}")

    inspection = st.session_state.get("pipeline_inspection")
    if inspection:
        st.subheader("Pipeline Inspector")
        report = inspection.get("pipeline_inspection", {})
        if report.get("status") == "healthy":
            st.success("All expected ATS and MLOps components were found.")
        else:
            st.warning("Some expected ATS or MLOps components are missing.")

        check_rows = [
            {
                "Component": name.replace("_", " ").title(),
                "Status": "Present" if details.get("exists") else "Missing",
                "Expected": details.get("expected_kind", ""),
            }
            for name, details in report.get("checks", {}).items()
        ]
        if check_rows:
            st.dataframe(
                pd.DataFrame(check_rows),
                use_container_width=True,
                hide_index=True,
            )
        if report.get("missing_components"):
            st.error("Missing: " + ", ".join(report["missing_components"]))
        with st.expander("Inspector agent summary"):
            st.markdown(inspection.get("agent_summary", "No summary returned."))

    st.markdown("---")
    st.subheader("Model evaluation")
    if st.button("Run evaluation", type="primary", use_container_width=True):
        with st.spinner("Evaluating the ATS model..."):
            try:
                result = run_mlops_evaluation(st.session_state.access_token)
                st.session_state.mlops_result = result
            except Exception as exc:
                st.error(f"Evaluation failed: {exc}")

    result = st.session_state.get("mlops_result")
    if result:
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
