"""The task tracker's pages answer as expected."""
from app import app

client = app.test_client()


def test_health():
    assert client.get("/health").get_json() == {"status": "ok"}


def test_lists_every_task():
    titles = [task["title"] for task in client.get("/tasks").get_json()]
    assert titles == ["Write the README", "Add a search box", "Review the pull request"]


def test_search_finds_matching_tasks():
    tasks = client.get("/search?q=pull").get_json()
    assert tasks == [{"title": "Review the pull request", "done": False}]
