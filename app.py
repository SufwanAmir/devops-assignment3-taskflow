from datetime import datetime
import os
import time

import pymysql
from flask import Flask, abort, flash, g, redirect, render_template, request, url_for

DB_CONFIG = {
    "host": os.getenv("DB_HOST", "localhost"),
    "port": int(os.getenv("DB_PORT", "3306")),
    "user": os.getenv("DB_USER", "taskflow"),
    "password": os.getenv("DB_PASSWORD", "taskflow"),
    "database": os.getenv("DB_NAME", "taskflow"),
    "cursorclass": pymysql.cursors.DictCursor,
    "autocommit": False,
    "connect_timeout": 5,
}

app = Flask(__name__)
app.config["SECRET_KEY"] = os.getenv("SECRET_KEY", "change-this-in-production")


def connect(retries=1, delay=2):
    for attempt in range(retries):
        try:
            return pymysql.connect(**DB_CONFIG)
        except pymysql.err.OperationalError:
            if attempt == retries - 1:
                raise
            time.sleep(delay)


def get_db():
    if "db" not in g:
        g.db = connect()
    return g.db


@app.teardown_appcontext
def close_db(_error):
    db = g.pop("db", None)
    if db is not None:
        db.close()


def init_db():
    # The MySQL container may still be starting, so wait for it.
    db = connect(retries=30)
    with db.cursor() as cur:
        cur.execute(
            """CREATE TABLE IF NOT EXISTS tasks (
            id INT AUTO_INCREMENT PRIMARY KEY,
            title VARCHAR(100) NOT NULL,
            description VARCHAR(500) NOT NULL DEFAULT '',
            status VARCHAR(20) NOT NULL DEFAULT 'Pending',
            created_at VARCHAR(25) NOT NULL
            )"""
        )
    db.commit()
    db.close()


def query(sql, params=(), fetch=None):
    db = get_db()
    with db.cursor() as cur:
        rowcount = cur.execute(sql, params)
        result = cur.fetchall() if fetch == "all" else cur.fetchone() if fetch == "one" else rowcount
    db.commit()
    return result


@app.get("/")
def index():
    tasks = query("SELECT * FROM tasks ORDER BY id DESC", fetch="all")
    return render_template("index.html", tasks=tasks)


@app.post("/tasks")
def create_task():
    title = request.form.get("title", "").strip()
    description = request.form.get("description", "").strip()
    if not title:
        flash("Task title is required.", "error")
        return redirect(url_for("index"))
    query(
        "INSERT INTO tasks (title, description, status, created_at) VALUES (%s, %s, %s, %s)",
        (title, description, "Pending", datetime.utcnow().isoformat(timespec="seconds")),
    )
    flash("Task created successfully.", "success")
    return redirect(url_for("index"))


@app.post("/tasks/<int:task_id>/toggle")
def toggle_task(task_id):
    task = query("SELECT * FROM tasks WHERE id = %s", (task_id,), fetch="one")
    if task is None:
        abort(404)
    new_status = "Completed" if task["status"] == "Pending" else "Pending"
    query("UPDATE tasks SET status = %s WHERE id = %s", (new_status, task_id))
    flash(f"Task marked {new_status.lower()}.", "success")
    return redirect(url_for("index"))


@app.post("/tasks/<int:task_id>/delete")
def delete_task(task_id):
    if query("DELETE FROM tasks WHERE id = %s", (task_id,)) == 0:
        abort(404)
    flash("Task deleted.", "success")
    return redirect(url_for("index"))


@app.get("/health")
def health():
    query("SELECT 1", fetch="one")
    return {"status": "ok", "database": "mysql"}, 200


init_db()

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)
