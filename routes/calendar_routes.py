from flask import Blueprint, render_template, session
from utils.db import get_db
from datetime import date

calendar_bp = Blueprint("calendar", __name__, url_prefix="/calendar")

@calendar_bp.route("/")
def calendar_view():
    db = get_db()

    tasks = db.execute("""
        SELECT t.*, c.name AS category_name
        FROM tasks t
        LEFT JOIN categories c ON t.category_id = c.id
        WHERE t.user_id = ?
        ORDER BY t.due_date ASC
    """, (session.get("user_id"),)).fetchall()

    # Pass today's date to template for highlighting
    return render_template(
        "calendar_view.html",
        tasks=tasks,
        current_date=str(date.today())
    )
