from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[2]

def inspect_pipeline() -> dict:
    """Check for expected Resume ATS project folders and files."""
    checks = {
        "backend": PROJECT_ROOT / "backend",
        "frontend": PROJECT_ROOT / "frontend",
        "requirements.txt": PROJECT_ROOT / "requirements.txt",
    }
    return {
        name: {
            "exists": path.exists(),
            "kind": "directory" if path.is_dir() else "file"
        }
        for name, path in checks.items()
    }
