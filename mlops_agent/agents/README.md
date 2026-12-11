# Separate Agno Agent Files

- `pipeline_inspector_agent.py`: checks project components.
- `model_evaluation_agent.py`: evaluates ATS model against labeled data.
- `experiment_tracking_agent.py`: logs evaluation metrics to MLflow.
- `model_comparison_agent.py`: fetches and compares MLflow runs.
- `model_version_manager_agent.py`: recommends a run/configuration.
- `../orchestrator.py`: invokes each agent sequentially.
- `../common.py`: shared Groq model and instruction helper.
- `../tools/`: shared Python tools used by agent files.

## Setup
Install:
`pip install -U agno groq mlflow scikit-learn pandas python-dotenv`

Set `.env`:
`GROQ_API_KEY=...`
`MLFLOW_TRACKING_URI=http://127.0.0.1:5000`
`MLFLOW_EXPERIMENT_NAME=AI-Resume-ATS-MLOps`

Start MLflow:
`mlflow server --host 127.0.0.1 --port 5000`

Run:
`python -m mlops_agent.orchestrator`

## Integration TODO
Connect `mlops_agent/ats_adapter.py` to the real ATS scoring function.
Evaluation requires a human-labeled dataset. Do not use the sample values as
valid model performance evidence.
