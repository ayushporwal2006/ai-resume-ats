from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[2]


_EXPECTED_COMPONENTS = {
    "backend": ("backend", "directory"),
    "backend_entrypoint": ("backend/main.py", "file"),
    "analysis_routes": ("backend/api/routes.py", "file"),
    "resume_analyzer": ("backend/services/resume_analyzer.py", "file"),
    "frontend": ("frontend", "directory"),
    "frontend_entrypoint": ("frontend/streamlit_app.py", "file"),
    "streamlit_views": ("frontend/views", "directory"),
    "requirements": ("requirements.txt", "file"),
    "supabase_schema": ("supabase/schema.sql", "file"),
    "mlops_agent": ("mlops_agent", "directory"),
    "pipeline_inspector_agent": (
        "mlops_agent/agents/pipeline_inspector_agent.py",
        "file",
    ),
    "evaluation_dataset": ("mlops_agent/evaluation/test_dataset.csv", "file"),
}


def inspect_pipeline() -> dict:
    """Check required ATS and MLOps components against the project tree."""
    checks = {}
    missing_components = []
    for name, (relative_path, expected_kind) in _EXPECTED_COMPONENTS.items():
        path = PROJECT_ROOT / relative_path
        is_directory = path.is_dir()
        is_file = path.is_file()
        exists = is_directory if expected_kind == "directory" else is_file
        kind = "directory" if is_directory else "file" if is_file else "missing"
        checks[name] = {
            "exists": exists,
            "kind": kind,
            "expected_kind": expected_kind,
        }
        if not exists:
            missing_components.append(name)

    return {
        "status": "healthy" if not missing_components else "issues_found",
        "checks": checks,
        "missing_components": missing_components,
    }
