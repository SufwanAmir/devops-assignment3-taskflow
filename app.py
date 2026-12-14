from datetime import datetime
from pathlib import Path
import sqlite3

from flask import Flask, abort, flash, g, redirect, render_template, request, url_for

BASE_DIR = Path(__file__).resolve().parent
DATABASE = BASE_DIR / "data" / "tasks.db"

app = Flask(__name__)
app.config["SECRET_KEY"] = "change-this-in-production"


def get_db():
    if "db" not in g:
        DATABASE.parent.mkdir(exist_ok=True)
        g.db = sqlite3.connect(DATABASE)
        g.db.row_factory = sqlite3.Row
    return g.db


@app.teardown_appcontext
def close_db(_error):
    db = g.pop("db", None)
    if db is not None:
        db.close()


def init_db():
    db = get_db()
    db.execute(
        """CREATE TABLE IF NOT EXISTS tasks (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        title TEXT NOT NULL,
        description TEXT NOT NULL DEFAULT '',
        status TEXT NOT NULL DEFAULT 'Pending',
        created_at TEXT NOT NULL
        )"""
    )
    db.commit()


@app.before_request
def initialise_database():
    init_db()


@app.get("/")
def index():
    tasks = get_db().execute("SELECT * FROM tasks ORDER BY id DESC").fetchall()
    return render_template("index.html", tasks=tasks)


@app.post("/tasks")
def create_task():
    title = request.form.get("title", "").strip()
    description = request.form.get("description", "").strip()
    if not title:
        flash("Task title is required.", "error")
        return redirect(url_for("index"))
    get_db().execute(
        "INSERT INTO tasks (title, description, status, created_at) VALUES (?, ?, ?, ?)",
        (title, description, "Pending", datetime.utcnow().isoformat(timespec="seconds")),
    )
    get_db().commit()
    flash("Task created successfully.", "success")
    return redirect(url_for("index"))


@app.post("/tasks/<int:task_id>/toggle")
def toggle_task(task_id):
    db = get_db()
    task = db.execute("SELECT * FROM tasks WHERE id = ?", (task_id,)).fetchone()
    if task is None:
        abort(404)
    new_status = "Completed" if task["status"] == "Pending" else "Pending"
    db.execute("UPDATE tasks SET status = ? WHERE id = ?", (new_status, task_id))
    db.commit()
    flash(f"Task marked {new_status.lower()}.", "success")
    return redirect(url_for("index"))


@app.post("/tasks/<int:task_id>/delete")
def delete_task(task_id):
    db = get_db()
    result = db.execute("DELETE FROM tasks WHERE id = ?", (task_id,))
    db.commit()
    if result.rowcount == 0:
        abort(404)
    flash("Task deleted.", "success")
    return redirect(url_for("index"))


@app.get("/health")
def health():
    return {"status": "ok"}, 200


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)
