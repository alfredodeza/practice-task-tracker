# The commands from each lesson

Every command typed in the lesson videos, in order. Run them from the root of
this repository, after the setup in README.md.

## 2.1.2 Starting and verifying a practice task tracker

```bash
ls
cat pyproject.toml
uv run pytest -q tests/test_app.py
uv run app.py &
curl 127.0.0.1:8105/tasks
curl "127.0.0.1:8105/search?q=pull"
```

## 2.1.3 Pushing a project to a public repository

```bash
git init -q -b main
git add .
git commit -m "First version of the task tracker"
gh repo view alfredodeza/practice-task-tracker
git remote add origin git@github.com:alfredodeza/practice-task-tracker.git
git push -u origin main
```

## 2.2.2 Pushing a practice token and seeing it blocked

```bash
uv run practice_token.py
cat slack-webhook.txt
git add slack-webhook.txt
git commit -m "Add the Slack webhook"
git push
git reset HEAD~1
git status --short
```

## 2.2.3 Adding a security policy to a repository

```bash
cp fixes/SECURITY.md SECURITY.md
cat SECURITY.md
git add SECURITY.md
git commit -m "Add a security policy"
git push
```

## 2.3.3 Fixing and verifying a code scanning alert

```bash
grep -n LIKE app.py
uv run pytest -q --tb=no
patch app.py fixes/parameterized-query.patch
grep -n LIKE app.py
uv run pytest -q
git commit -am "Use a parameterized query for search"
git push
```

## 2.4.2 Configuring Dependabot for uv and Actions

```bash
mkdir .github
cp fixes/dependabot.yml .github/dependabot.yml
cat .github/dependabot.yml
git add .github
git commit -m "Check for new versions weekly"
git push
```

## 3.1.3 Writing a pinned, least-privilege workflow

```bash
mkdir .github/workflows
cp fixes/checks.yml .github/workflows/checks.yml
head -7 .github/workflows/checks.yml
tail -6 .github/workflows/checks.yml
git ls-remote https://github.com/actions/checkout v7.0.1
git add .github
git commit -m "Run the tests on every push"
git push
gh run watch --exit-status
```

## 3.1.4 Running Bandit on every push

```bash
uv run bandit app.py
patch app.py fixes/debug-mode.patch
uv run bandit app.py
patch -R app.py fixes/debug-mode.patch
patch .github/workflows/checks.yml fixes/bandit-job.patch
tail -7 .github/workflows/checks.yml
git commit -am "Run Bandit on every push"
git push
gh run watch --exit-status
```

## 3.2.2 Scanning with Grype on a schedule

```bash
syft -q uv.lock
syft -q uv.lock -o spdx-json=sbom.json
grype -q sbom:sbom.json
cp fixes/scan.yml .github/workflows/scan.yml
head -9 .github/workflows/scan.yml
grep -n uses .github/workflows/scan.yml
git add .github
git commit -m "Scan the packages every Monday"
git push
```

## 3.2.3 Sending scan results to code scanning

```bash
patch .github/workflows/scan.yml fixes/sarif-upload.patch
tail -16 .github/workflows/scan.yml
git commit -am "Send scan results to code scanning"
git push
gh workflow run scan.yml
gh run watch --exit-status
```

## 3.3.2 Adding dependency review to pull requests

```bash
patch .github/workflows/checks.yml fixes/dependency-review-job.patch
tail -9 .github/workflows/checks.yml
git commit -am "Review new dependencies on pull requests"
git push
gh run watch --exit-status
```

## 3.4.1 Grouping Dependabot's version updates

```bash
patch .github/dependabot.yml fixes/dependabot-groups.patch
cat .github/dependabot.yml
git commit -am "Group the version updates"
git push
```
