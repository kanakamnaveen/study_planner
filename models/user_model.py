from utils.db import get_db
from werkzeug.security import generate_password_hash, check_password_hash


def create_user(username, password, role="user"):
    db = get_db()
    cursor = db.cursor()
    password_hash = generate_password_hash(password)
    cursor.execute(
        "INSERT INTO users (username, password_hash, role) VALUES (?, ?, ?)",
        (username, password_hash, role),
    )
    db.commit()
    return cursor.lastrowid


def get_user_by_username(username):
    db = get_db()
    cursor = db.cursor()
    cursor.execute(
        "SELECT id, username, password_hash, role FROM users WHERE username = ?",
        (username,),
    )
    return cursor.fetchone()


def get_user_by_id(user_id):
    db = get_db()
    cursor = db.cursor()
    cursor.execute(
        "SELECT id, username, role FROM users WHERE id = ?",
        (user_id,),
    )
    return cursor.fetchone()


def check_user_credentials(username, password):
    user = get_user_by_username(username)
    if user and check_password_hash(user["password_hash"], password):
        return user
    return None


def count_users():
    db = get_db()
    cursor = db.cursor()
    cursor.execute("SELECT COUNT(*) AS count FROM users")
    row = cursor.fetchone()
    return row["count"] if row else 0
