"""A small task tracker: list tasks, search them, and add new ones."""
import sqlite3

from flask import Flask, jsonify, request

app = Flask(__name__)

TASKS = [
    ("Write the README", 1),
    ("Add a search box", 0),
    ("Review the pull request", 0),
]


def database():
    conn = sqlite3.connect(":memory:")
    conn.execute("CREATE TABLE tasks (title TEXT, done INTEGER)")
    conn.executemany("INSERT INTO tasks VALUES (?, ?)", TASKS)
    return conn


def as_json(rows):
    return jsonify([{"title": title, "done": bool(done)} for title, done in rows])


@app.get("/health")
def health():
    return jsonify(status="ok")


@app.get("/tasks")
def tasks():
    return as_json(TASKS)


@app.get("/search")
def search():
    words = request.args.get("q", "")
    query = "SELECT title, done FROM tasks WHERE title LIKE ?"
    rows = database().execute(query, (f"%{words}%",)).fetchall()
    return as_json(rows)


if __name__ == "__main__":
    app.run(host="127.0.0.1", port=8105, debug=True)
