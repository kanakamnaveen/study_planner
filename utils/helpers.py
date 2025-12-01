from datetime import datetime, date


def parse_date(date_str):
    if not date_str:
        return None
    try:
        return datetime.strptime(date_str, "%Y-%m-%d").date()
    except ValueError:
        return None


def get_badge_for_task(due_date_str, status, priority):
    today = date.today()
    due_date = parse_date(due_date_str)

    # Default
    badge_class = "bg-secondary"
    badge_label = status.capitalize()

    if status == "completed":
        badge_class = "bg-success"
        badge_label = "Completed"
    else:
        if due_date:
            if due_date < today:
                badge_class = "bg-danger"
                badge_label = "Overdue"
            elif (due_date - today).days <= 2:
                badge_class = "bg-warning text-dark"
                badge_label = "Due Soon"
            else:
                badge_class = "bg-info text-dark"
                badge_label = "Upcoming"

    # You could also incorporate priority text visually if desired
    return badge_class, badge_label


def attach_badges_to_tasks(tasks):
    # tasks: list of sqlite3.Row
    new_tasks = []
    for t in tasks:
        badge_class, badge_label = get_badge_for_task(t["due_date"], t["status"], t["priority"])
        # Create a shallow copy dict-like
        row = dict(t)
        row["badge_class"] = f"badge {badge_class}"
        row["badge_label"] = badge_label
        new_tasks.append(row)
    return new_tasks
