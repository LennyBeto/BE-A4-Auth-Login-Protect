import sqlite3

DB_FILE = "tasks.db"

def get_db_connection():
    conn = sqlite3.connect(DB_FILE)
    conn.row_factory = sqlite3.Row
    return conn

def create_table():
    conn = get_db_connection()
    conn.execute(
    """
    CREATE TABLE IF NOT EXISTS tasks (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        title TEXT NOT NULL,
        done BOOLEAN NOT NULL DEFAULT 0
    )
    """
    )
    conn.commit()
    conn.close()

def seed_if_empty():
    conn = get_db_connection()
    count = conn.execute("SELECT COUNT(*) FROM tasks").fetchone()[0]

    if count == 0:
        conn.executemany("INSERT INTO tasks (title, done) VALUES (?, ?)", [
            ("Buy Milk", 0),
            ("Walk the dog", 1),
            ("Write README", 0)
        ])
        conn.commit()
    conn.close()

def init_db():
    create_table()
    seed_if_empty()

    # ---- Stage 1: read queries ----
def get_all_tasks():
    conn = get_db_connection()
    rows = conn.execute("SELECT * FROM tasks").fetchall()
    conn.close()
    return [{**dict(row), "done": bool(row["done"])} for row in rows]
 
 
def get_task_by_id(task_id: int):
    conn = get_db_connection()
    row = conn.execute("SELECT * FROM tasks WHERE id = ?", (task_id,)).fetchone()
    conn.close()
    return {**dict(row), "done": bool(row["done"])} if row else None

 # ---- Stage 2: create query ----
def insert_task(title: str):
    conn = get_db_connection()
    cursor = conn.execute(
        "INSERT INTO tasks (title, done) VALUES (?, ?)", (title, 0)
    )
    conn.commit()
    new_id = cursor.lastrowid
    conn.close()
    return get_task_by_id(new_id)

# ---- Stage 3: update / delete queries ----
def update_task(task_id: int, title: str | None, done: bool | None):
    """Updates only the fields that were provided. Returns None if the id doesn't exist."""
    if get_task_by_id(task_id) is None:
        return None
 
    conn = get_db_connection()
    if title is not None:
        conn.execute("UPDATE tasks SET title = ? WHERE id = ?", (title, task_id))
    if done is not None:
        conn.execute("UPDATE tasks SET done = ? WHERE id = ?", (int(done), task_id))
    conn.commit()
    conn.close()
 
    return get_task_by_id(task_id)