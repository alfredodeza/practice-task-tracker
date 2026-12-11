"""The files in fixes/ are what they claim to be: pinned, limited, and valid."""
import re
import shutil
import subprocess
import sys
from pathlib import Path

import pytest
import yaml

ROOT = Path(__file__).resolve().parent.parent
FIXES = ROOT / "fixes"
SHA = re.compile(r"^[\w.-]+/[\w./-]+@[0-9a-f]{40}$")


def patched(tmp_path, name, *patches):
    copy = tmp_path / name
    shutil.copy(FIXES / name if (FIXES / name).exists() else ROOT / name, copy)
    for patch in patches:
        subprocess.run(["patch", "-s", str(copy), str(FIXES / patch)], check=True)
    return copy


def workflow_steps(path):
    workflow = yaml.safe_load(path.read_text())
    return workflow, [step for job in workflow["jobs"].values() for step in job["steps"]]


@pytest.mark.parametrize("name, patches", [
    ("checks.yml", ()), ("checks.yml", ("bandit-job.patch",)),
    ("checks.yml", ("bandit-job.patch", "dependency-review-job.patch")),
    ("scan.yml", ()), ("scan.yml", ("sarif-upload.patch",)),
])
def test_workflows_are_pinned_and_read_only(tmp_path, name, patches):
    workflow, steps = workflow_steps(patched(tmp_path, name, *patches))
    assert workflow["permissions"] == {"contents": "read"}
    uses = [step["uses"] for step in steps if "uses" in step]
    assert uses and all(SHA.match(u) for u in uses), uses
    text = (tmp_path / name).read_text()
    assert all(f"{u} # v" in text for u in uses)


def test_only_the_upload_job_can_write_security_events(tmp_path):
    workflow, steps = workflow_steps(patched(tmp_path, "scan.yml", "sarif-upload.patch"))
    assert workflow["jobs"]["packages"]["permissions"]["security-events"] == "write"
    triggers = workflow[True]  # YAML reads the key `on` as true
    assert triggers["schedule"] and "workflow_dispatch" in triggers
    assert any(step["uses"].startswith("github/codeql-action/upload-sarif@") for step in steps if "uses" in step)


def test_dependency_review_runs_on_pull_requests_only(tmp_path):
    workflow, steps = workflow_steps(patched(tmp_path, "checks.yml", "bandit-job.patch", "dependency-review-job.patch"))
    job = workflow["jobs"]["dependency-review"]
    assert job["if"] == "github.event_name == 'pull_request'" and "permissions" not in job
    review = [s for s in job["steps"] if s.get("uses", "").startswith("actions/dependency-review-action@")]
    assert review and review[0]["with"]["fail-on-severity"] == "moderate"
    assert set(workflow["jobs"]) == {"tests", "bandit", "dependency-review"}


def test_dependabot_watches_uv_and_actions(tmp_path):
    for patches in [(), ("dependabot-groups.patch",)]:
        config = yaml.safe_load(patched(tmp_path, "dependabot.yml", *patches).read_text())
        ecosystems = [u["package-ecosystem"] for u in config["updates"]]
        assert ecosystems == ["uv", "github-actions"]
    assert all("groups" in u for u in config["updates"])


def bandit(path):
    return subprocess.run([sys.executable, "-m", "bandit", "-q", str(path)], capture_output=True, text=True)


def test_bandit_flags_the_query_then_passes_then_flags_debug(tmp_path):
    start = tmp_path / "start"
    start.mkdir()
    app = patched(start, "app.py")
    if "debug=True" in app.read_text():  # debug mode on: take it back out to see the start
        subprocess.run(["patch", "-s", "-R", str(app), str(FIXES / "debug-mode.patch")], check=True)
    if "LIKE ?" in app.read_text():  # already fixed: take the fix back out to see the start
        subprocess.run(["patch", "-s", "-R", str(app), str(FIXES / "parameterized-query.patch")], check=True)
    assert "B608" in bandit(app).stdout
    subprocess.run(["patch", "-s", str(app), str(FIXES / "parameterized-query.patch")], check=True)
    assert bandit(app).returncode == 0
    subprocess.run(["patch", "-s", str(app), str(FIXES / "debug-mode.patch")], check=True)
    result = bandit(app)
    assert result.returncode == 1 and "B201" in result.stdout


def test_practice_token_has_a_webhooks_shape(tmp_path):
    subprocess.run([sys.executable, str(ROOT / "practice_token.py")], cwd=tmp_path, check=True)
    url = (tmp_path / "slack-webhook.txt").read_text().strip()
    assert re.fullmatch(r"https://hooks\.slack\.com/services/T[A-Z0-9]{8}/B[A-Z0-9]{10}/[A-Za-z0-9]{24}", url)
