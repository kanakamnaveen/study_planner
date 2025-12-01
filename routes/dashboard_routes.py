from flask import Blueprint, render_template, session
from utils.decorators import login_required, admin_required
from utils.db import get_db
from models.user_model import get_user_by_id, count_users
from models.task_model import count_tasks_for_user
from models.category_model import count_categories
from utils.helpers import attach_badges_to_tasks

dashboard_bp = Blueprint("dashboard", __name__)


@dashboard_bp.route("/")
@login_required
def index():
    user_id = session["user_id"]
    db = get_db()
    cursor = db.cursor()

    # Tasks due today
    cursor.execute(
        """
        SELECT COUNT(*) AS count
        FROM tasks
        WHERE user_id = ?
          AND DATE(due_date) = DATE('now')
        """,
        (user_id,),
    )
    tasks_today = cursor.fetchone()["count"]

    # Overdue tasks
    cursor.execute(
        """
        SELECT COUNT(*) AS count
        FROM tasks
        WHERE user_id = ?
          AND status = 'pending'
          AND DATE(due_date) < DATE('now')
        """,
        (user_id,),
    )
    tasks_overdue = cursor.fetchone()["count"]

    # Total tasks
    cursor.execute(
        "SELECT COUNT(*) AS count FROM tasks WHERE user_id = ?",
        (user_id,),
    )
    total_tasks = cursor.fetchone()["count"]

    # Tasks by category
    cursor.execute(
        """
        SELECT c.name AS category_name, COUNT(t.id) AS count
        FROM categories c
        LEFT JOIN tasks t ON t.category_id = c.id AND t.user_id = ?
        GROUP BY c.id
        ORDER BY c.name
        """,
        (user_id,),
    )
    by_category = cursor.fetchall()

    # Upcoming tasks (next few)
    cursor.execute(
        """
        SELECT t.*, c.name AS category_name
        FROM tasks t
        LEFT JOIN categories c ON t.category_id = c.id
        WHERE t.user_id = ?
        ORDER BY t.due_date ASC
        LIMIT 5
        """,
        (user_id,),
    )
    upcoming_tasks = cursor.fetchall()
    upcoming_tasks = attach_badges_to_tasks(upcoming_tasks)

    stats = {
        "tasks_today": tasks_today,
        "tasks_overdue": tasks_overdue,
        "total_tasks": total_tasks,
        "by_category": by_category,
    }

    return render_template("dashboard.html", stats=stats, upcoming_tasks=upcoming_tasks)


@dashboard_bp.route("/admin")
@admin_required
def admin_dashboard():
    db = get_db()
    cursor = db.cursor()

    # Summary counts
    total_users = count_users()
    total_categories = count_categories()
    cursor.execute("SELECT COUNT(*) AS count FROM tasks")
    total_tasks = cursor.fetchone()["count"]

    # Recent tasks
    cursor.execute(
        """
        SELECT t.*, u.username, c.name AS category_name
        FROM tasks t
        LEFT JOIN users u ON t.user_id = u.id
        LEFT JOIN categories c ON t.category_id = c.id
        ORDER BY t.created_at DESC
        LIMIT 10
        """
    )
    recent_tasks = cursor.fetchall()

    summary = {
        "total_users": total_users,
        "total_tasks": total_tasks,
        "total_categories": total_categories,
    }

    return render_template("admin_dashboard.html", summary=summary, recent_tasks=recent_tasks)


@dashboard_bp.route("/profile")
@login_required
def profile():
    user_id = session["user_id"]
    user = get_user_by_id(user_id)
    counts = count_tasks_for_user(user_id)
    return render_template("profile.html", user=user, counts=counts)
