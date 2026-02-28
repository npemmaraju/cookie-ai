import sqlite3

def init_db():
    conn = sqlite3.connect("cookie_tasks.db")
    conn.execute("""
        CREATE TABLE IF NOT EXISTS tasks (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT NOT NULL,
            status TEXT DEFAULT 'pending',
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)
    conn.commit()
    conn.close()

def add_task(title):
    conn = sqlite3.connect("cookie_tasks.db")
    conn.execute("INSERT INTO tasks (title) VALUES (?)", (title,))
    conn.commit()
    conn.close()

def get_tasks():
    conn = sqlite3.connect("cookie_tasks.db")
    tasks = conn.execute("SELECT * FROM tasks").fetchall()
    conn.close()
    return tasks