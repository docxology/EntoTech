"""Check the action references consumed by the three CI jobs."""

import re

import yaml

from entotech.project_paths import PROJECT_ROOT


def test_remote_ci_actions_use_immutable_commits():
    workflow = PROJECT_ROOT / ".github" / "workflows" / "ci.yml"
    jobs = yaml.safe_load(workflow.read_text(encoding="utf-8"))["jobs"]
    refs = [
        step["uses"]
        for job in jobs.values()
        for step in [job, *job.get("steps", [])]
        if "uses" in step and not step["uses"].startswith("./")
    ]
    assert refs
    for ref in refs:
        assert re.fullmatch(r"[^@]+@[0-9a-f]{40}", ref), ref


def test_dependabot_tracks_action_pins():
    path = PROJECT_ROOT / ".github" / "dependabot.yml"
    updates = yaml.safe_load(path.read_text(encoding="utf-8"))["updates"]
    assert any(
        update["package-ecosystem"] == "github-actions" and update["directory"] == "/"
        for update in updates
    )
