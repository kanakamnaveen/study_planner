from utils.db import get_db


def create_category(name, description=None):
    db = get_db()
    cursor = db.cursor()
    cursor.execute(
        "INSERT INTO categories (name, description) VALUES (?, ?)",
        (name, description),
    )
    db.commit()
    return cursor.lastrowid


def get_all_categories():
    db = get_db()
    cursor = db.cursor()
    cursor.execute(
        "SELECT id, name, description FROM categories ORDER BY name ASC"
    )
    return cursor.fetchall()


def count_categories():
    db = get_db()
    cursor = db.cursor()
    cursor.execute("SELECT COUNT(*) AS count FROM categories")
    row = cursor.fetchone()
    return row["count"] if row else 0
