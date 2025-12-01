def validate_login_form(form):
    errors = {}
    if not form.get("username", "").strip():
        errors["username"] = "Username is required."
    if not form.get("password"):
        errors["password"] = "Password is required."
    return errors


def validate_register_form(form):
    errors = {}
    if not form.get("username", "").strip():
        errors["username"] = "Username is required."
    if not form.get("password"):
        errors["password"] = "Password is required."
    elif len(form["password"]) < 4:
        errors["password_len"] = "Password must be at least 4 characters."
    return errors


def validate_task_form(form, editing=False):
    errors = {}
    title = form.get("title", "").strip()
    due_date = form.get("due_date", "").strip()
    priority = form.get("priority", "").strip()

    if not title:
        errors["title"] = "Title is required."
    if not due_date:
        errors["due_date"] = "Due date is required."
    if priority not in ("low", "medium", "high"):
        errors["priority"] = "Priority must be low, medium, or high."

    if editing:
        status = form.get("status", "").strip()
        if status not in ("pending", "completed"):
            errors["status"] = "Status must be pending or completed."

    return errors
