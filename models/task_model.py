from utils.db import get_db
from utils.helpers import attach_badges_to_tasks


def create_task(title, description, due_date, priority, user_id, category_id=None):
    db = get_db()
    cursor = db.cursor()
    cursor.execute(
        """
        INSERT INTO tasks (title, description, due_date, priority, status,
                           user_id, category_id)
        VALUES (?, ?, ?, ?, 'pending', ?, ?)
        """,
        (title, description, due_date, priority, user_id, category_id),
    )
    db.commit()
    return cursor.lastrowid


def update_task(task_id, title, description, due_date, priority, status, category_id):
    db = get_db()
    cursor = db.cursor()
    cursor.execute(
        """
        UPDATE tasks
        SET title = ?, description = ?, due_date = ?, priority = ?,
            status = ?, category_id = ?
        WHERE id = ?
        """,
        (title, description, due_date, priority, status, category_id, task_id),
    )
    db.commit()


def delete_task(task_id, user_id=None, is_admin=False):
    db = get_db()
    cursor = db.cursor()
    if is_admin:
        cursor.execute("DELETE FROM tasks WHERE id = ?", (task_id,))
    else:
        cursor.execute("DELETE FROM tasks WHERE id = ? AND user_id = ?", (task_id, user_id))
    db.commit()


def get_task(task_id, user_id=None, is_admin=False):
    db = get_db()
    cursor = db.cursor()
    if is_admin:
        cursor.execute(
            """
            SELECT t.*, c.name AS category_name
            FROM tasks t
            LEFT JOIN categories c ON t.category_id = c.id
            WHERE t.id = ?
            """,
            (task_id,),
        )
    else:
        cursor.execute(
            """
            SELECT t.*, c.name AS category_name
            FROM tasks t
            LEFT JOIN categories c ON t.category_id = c.id
            WHERE t.id = ? AND t.user_id = ?
            """,
            (task_id, user_id),
        )
    task = cursor.fetchone()
    if task:
        tasks = attach_badges_to_tasks([task])
        return tasks[0]
    return None


def get_tasks_for_user(user_id):
    db = get_db()
    cursor = db.cursor()
    cursor.execute(
        """
        SELECT t.*, c.name AS category_name
        FROM tasks t
        LEFT JOIN categories c ON t.category_id = c.id
        WHERE t.user_id = ?
        ORDER BY t.due_date ASC
        """,
        (user_id,),
    )
    tasks = cursor.fetchall()
    return attach_badges_to_tasks(tasks)


def search_tasks(user_id, filters):
    db = get_db()
    cursor = db.cursor()
    query = """
        SELECT t.*, c.name AS category_name
        FROM tasks t
        LEFT JOIN categories c ON t.category_id = c.id
        WHERE t.user_id = ?
    """
    params = [user_id]

    if filters.get("title"):
        query += " AND t.title LIKE ?"
        params.append(f"%{filters['title']}%")
    if filters.get("category_id"):
        query += " AND t.category_id = ?"
        params.append(filters["category_id"])
    if filters.get("priority"):
        query += " AND t.priority = ?"
        params.append(filters["priority"])
    if filters.get("from_date"):
        query += " AND t.due_date >= ?"
        params.append(filters["from_date"])
    if filters.get("to_date"):
        query += " AND t.due_date <= ?"
        params.append(filters["to_date"])

    query += " ORDER BY t.due_date ASC"

    cursor.execute(query, params)
    tasks = cursor.fetchall()
    return attach_badges_to_tasks(tasks)


def count_tasks_for_user(user_id):
    db = get_db()
    cursor = db.cursor()
    cursor.execute(
        "SELECT COUNT(*) AS total FROM tasks WHERE user_id = ?",
        (user_id,),
    )
    total = cursor.fetchone()["total"]
    cursor.execute(
        "SELECT COUNT(*) AS pending FROM tasks WHERE user_id = ? AND status = 'pending'",
        (user_id,),
    )
    pending = cursor.fetchone()["pending"]
    cursor.execute(
        "SELECT COUNT(*) AS completed FROM tasks WHERE user_id = ? AND status = 'completed'",
        (user_id,),
    )
    completed = cursor.fetchone()["completed"]
    return {"total_tasks": total, "pending": pending, "completed": completed}
