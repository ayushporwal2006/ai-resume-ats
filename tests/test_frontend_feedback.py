import unittest

from frontend.components._helpers import get_severity_style
from frontend.components.action_items import _collect_action_items
from frontend.components.detailed_feedback import (
    SEVERITY_ORDER,
    _group_by_severity,
)


class FrontendFeedbackTests(unittest.TestCase):
    def test_moderate_feedback_is_rendered_in_the_medium_group(self):
        issue = {
            "severity_level": "Moderate",
            "issue_title": "Missing education section",
        }

        grouped = _group_by_severity([issue])

        self.assertEqual(grouped["medium"], [issue])
        self.assertNotIn("moderate", SEVERITY_ORDER)

    def test_moderate_feedback_uses_medium_style_and_action_priority(self):
        issue = {
            "severity_level": "Moderate",
            "issue_title": "Missing education section",
            "action_items": ["Add an education section"],
        }

        icon, _, _ = get_severity_style(issue["severity_level"])
        action_items = _collect_action_items({"detailed_feedback": [issue]})

        self.assertEqual(icon, "🟡")
        self.assertEqual(
            action_items,
            [("medium", "Missing education section", ["Add an education section"])],
        )

    def test_action_items_group_actions_under_their_issue_title(self):
        issues = [
            {
                "severity_level": "Moderate",
                "issue_title": "Most Skills Lack Supporting Evidence",
                "action_items": ["Add project evidence for Python"],
            },
            {
                "severity_level": "Moderate",
                "issue_title": "Most Skills Lack Supporting Evidence",
                "action_items": ["Remove unsupported skills"],
            },
        ]

        grouped = _collect_action_items({"detailed_feedback": issues})

        self.assertEqual(
            grouped,
            [(
                "medium",
                "Most Skills Lack Supporting Evidence",
                ["Add project evidence for Python", "Remove unsupported skills"],
            )],
        )


if __name__ == "__main__":
    unittest.main()
