import unittest

from backend.services.feedback_engine import analyze_issues


class FeedbackEngineTests(unittest.TestCase):
    def test_unvalidated_skills_share_one_action_instead_of_repeating_a_template(self):
        issues = analyze_issues(
            resume_text="",
            parsed_resume={},
            skills=[],
            projects=[],
            action_verbs=[],
            skill_validation={
                "unvalidated_skills": ["Python", "C++", "SQL"],
                "validated_skills": [],
            },
            scores={},
        )
        issue = next(
            item for item in issues
            if item.issue_title == "Most Skills Lack Supporting Evidence"
        )

        self.assertEqual(
            issue.action_items[0],
            "Add project or experience evidence for these skills: 'Python', 'C++', 'SQL'.",
        )


if __name__ == "__main__":
    unittest.main()
