import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from mlops_agent.tools import pipeline_tools


class PipelineInspectorTests(unittest.TestCase):
    def test_reports_missing_components(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            (root / "backend").mkdir()
            (root / "backend" / "main.py").write_text("", encoding="utf-8")

            with patch.object(pipeline_tools, "PROJECT_ROOT", root):
                result = pipeline_tools.inspect_pipeline()

        self.assertEqual(result["status"], "issues_found")
        self.assertTrue(result["checks"]["backend"]["exists"])
        self.assertFalse(result["checks"]["frontend"]["exists"])
        self.assertIn("frontend", result["missing_components"])

    def test_reports_all_components_when_expected_paths_exist(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            for relative_path, expected_kind in pipeline_tools._EXPECTED_COMPONENTS.values():
                path = root / relative_path
                if expected_kind == "directory":
                    path.mkdir(parents=True, exist_ok=True)
                else:
                    path.parent.mkdir(parents=True, exist_ok=True)
                    path.write_text("", encoding="utf-8")

            with patch.object(pipeline_tools, "PROJECT_ROOT", root):
                result = pipeline_tools.inspect_pipeline()

        self.assertEqual(result["status"], "healthy")
        self.assertEqual(result["missing_components"], [])
        self.assertTrue(all(check["exists"] for check in result["checks"].values()))


if __name__ == "__main__":
    unittest.main()
