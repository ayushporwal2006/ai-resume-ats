from typing import Any, Dict, List, Tuple

import streamlit as st

from frontend.components._helpers import normalize_severity


SEVERITY_RANK = {"critical": 0, "high": 1, "medium": 2, "low": 3}


def _collect_action_items(analysis: Dict[str, Any]) -> List[Tuple[str, str, List[str]]]:
    """Return grouped (severity, source_title, action_texts) items."""
    grouped: Dict[Tuple[str, str], List[str]] = {}

    for issue in analysis.get("detailed_feedback") or []:
        level = normalize_severity(issue.get("severity_level"))
        title = issue.get("issue_title", "")
        for action in issue.get("action_items") or []:
            actions = grouped.setdefault((level, title), [])
            if action not in actions:
                actions.append(action)

    if not grouped:
        for suggestion in analysis.get("suggestions") or []:
            actions = grouped.setdefault(("medium", "General"), [])
            if suggestion not in actions:
                actions.append(suggestion)

    return sorted(
        (
            (level, title, actions)
            for (level, title), actions in grouped.items()
        ),
        key=lambda row: SEVERITY_RANK.get(row[0], 99),
    )


def display_action_items(analysis: Dict[str, Any]) -> None:
    items = _collect_action_items(analysis)
    if not items:
        return

    st.markdown("### ⚡ Action Items")
    st.caption("Concrete steps to improve your score, sorted by urgency.")

    for level, source, actions in items:
        icon = {"critical": "🔴", "high": "🟠", "medium": "🟡", "low": "🟢"}.get(level, "🟢")
        action_list = "\n".join(f"  - {action}" for action in actions)
        st.markdown(f"- {icon} **{source}**\n{action_list}")
