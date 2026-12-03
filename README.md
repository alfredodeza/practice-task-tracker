# Practice task tracker

A small Flask task tracker, and the steps that let GitHub keep its repository secure:
secret scanning and push protection, a security policy and private vulnerability reporting,
code scanning with CodeQL, Dependabot alerts and updates, and a pinned, least-privilege
workflow that runs the tests and Bandit on every push and Syft and Grype every Monday, with
the results in code scanning and a ruleset that requires the checks.

The project starts with weaknesses on purpose: an older Flask and an older pytest that both
have published security advisories, and a search query built from what the user types. The
site only ever runs on your own computer, at `127.0.0.1:8105`. Never point these examples at
a site you don't own.

## Setup

You need:

* [uv](https://docs.astral.sh/uv/), which installs Python 3.12 and the pinned packages
  (`uv sync`).
* Git, and the [GitHub CLI](https://cli.github.com) signed in with `gh auth login`.
* `curl` and `patch`, which most systems already have.
* [Syft](https://github.com/anchore/syft) 1.57.1 and [Grype](https://github.com/anchore/grype)
  0.121.3, from their releases pages or with `mise use syft@1.57.1 grype@0.121.3`.

## Your own practice repository

This repository is the one from the videos, with every change already in it. Every GitHub
step happens in a repository of your own, so start from its first version, tagged `start`:
download https://github.com/alfredodeza/practice-task-tracker/archive/refs/tags/start.zip,
unzip it, make an empty **public** repository on GitHub with your own account, and in the
unzipped folder run:

```bash
git init -q -b main
git add .
git commit -m "First version of the task tracker"
git remote add origin git@github.com:<you>/practice-task-tracker.git
git push -u origin main
```

## The lessons, in order

1. Start it and check it: `uv run pytest -q tests/test_app.py`, `uv run app.py &`, then
   `curl 127.0.0.1:8105/tasks` and `curl "127.0.0.1:8105/search?q=pull"`. Stop it with
   `kill %1`.
2. Push it to your own public repository (above).
3. In the repository's Settings, Advanced Security: turn on Secret Protection and push
   protection.
4. `uv run practice_token.py` writes a made-up Slack webhook address to `slack-webhook.txt`.
   Add it, commit it and `git push`: the push is refused. Take the commit back with
   `git reset HEAD~1`, and delete the file.
5. `cp fixes/SECURITY.md SECURITY.md`, commit and push. Then, in Settings, Advanced Security,
   enable private vulnerability reporting.
6. Turn on code scanning (CodeQL, default setup) and read its SQL injection alert. Then
   `uv run pytest -q --tb=no` (the search test fails), `patch app.py
   fixes/parameterized-query.patch`, `uv run pytest -q` (every test passes), commit and push.
7. Turn on Dependabot alerts and security updates. `mkdir .github`, `cp fixes/dependabot.yml
   .github/dependabot.yml`, commit and push. Merge Dependabot's pull request for Flask.
8. `git pull`, then `mkdir .github/workflows`, `cp fixes/checks.yml
   .github/workflows/checks.yml`, commit and push. `git ls-remote
   https://github.com/actions/checkout v7.0.1` shows the commit the workflow is pinned to.
9. `uv run bandit app.py`; to see it catch something, `patch app.py fixes/debug-mode.patch`,
   run it again, then `patch -R app.py fixes/debug-mode.patch`. Add the job with `patch
   .github/workflows/checks.yml fixes/bandit-job.patch`, commit and push.
10. `syft -q uv.lock`, `syft -q uv.lock -o spdx-json=sbom.json`, `grype -q sbom:sbom.json`.
    Then `cp fixes/scan.yml .github/workflows/scan.yml`, commit and push.
11. `patch .github/workflows/scan.yml fixes/sarif-upload.patch`, commit, push, and
    `gh workflow run scan.yml`. Read Grype's alert in code scanning.
12. `patch .github/dependabot.yml fixes/dependabot-groups.patch`, commit and push.
13. In Settings, Rules, Rulesets: a branch ruleset on the default branch that requires the
    `tests` and `bandit` checks. A pull request with `fixes/debug-mode.patch` applied is then
    blocked by Bandit.
14. Merge Dependabot's pull request for pytest once its checks pass, and check that no
    Dependabot alert is left open.

`LESSONS.md` lists every command the videos type, in order.

## Tests

`make test` runs every test on a copy of the project with the search fix applied, so it
passes at any point. `uv run pytest -q` runs them on the project as it is: until the search
is fixed, the search test fails on purpose.
