from flask import Blueprint, render_template, request, redirect, url_for, flash, session, abort
from utils.decorators import login_required
from models.task_model import (
    create_task,
    get_tasks_for_user,
    get_task,
    update_task,
    delete_task,
    search_tasks,
)
from models.category_model import get_all_categories
from utils.validators import validate_task_form

task_bp = Blueprint("task", __name__, url_prefix="/tasks")


@task_bp.route("/")
@login_required
def list_tasks():
    user_id = session["user_id"]
    tasks = get_tasks_for_user(user_id)
    return render_template("view_tasks.html", tasks=tasks)


@task_bp.route("/add", methods=["GET", "POST"])
@login_required
def add_task():
    categories = get_all_categories()
    if request.method == "POST":
        errors = validate_task_form(request.form)
        if errors:
            for e in errors.values():
                flash(e, "danger")
            return render_template("add_task.html", categories=categories)

        title = request.form["title"].strip()
        description = request.form.get("description", "").strip()
        category_id = request.form.get("category_id") or None
        due_date = request.form["due_date"]
        priority = request.form["priority"]
        user_id = session["user_id"]

        if category_id:
            category_id = int(category_id)

        create_task(title, description, due_date, priority, user_id, category_id)
        flash("Task created successfully.", "success")
        return redirect(url_for("task.list_tasks"))

    return render_template("add_task.html", categories=categories)


@task_bp.route("/<int:task_id>/edit", methods=["GET", "POST"])
@login_required
def edit_task(task_id):
    user_id = session["user_id"]
    is_admin = session.get("user_role") == "admin"
    task = get_task(task_id, user_id=user_id, is_admin=is_admin)
    if not task:
        abort(404)

    categories = get_all_categories()

    if request.method == "POST":
        errors = validate_task_form(request.form, editing=True)
        if errors:
            for e in errors.values():
                flash(e, "danger")
            return render_template("edit_task.html", task=task, categories=categories)

        title = request.form["title"].strip()
        description = request.form.get("description", "").strip()
        category_id = request.form.get("category_id") or None
        due_date = request.form["due_date"]
        priority = request.form["priority"]
        status = request.form["status"]

        if category_id:
            category_id = int(category_id)

        update_task(task_id, title, description, due_date, priority, status, category_id)
        flash("Task updated successfully.", "success")
        return redirect(url_for("task.list_tasks"))

    return render_template("edit_task.html", task=task, categories=categories)


@task_bp.route("/<int:task_id>/delete", endpoint="delete_task")
@login_required
def delete_task_route(task_id):
    user_id = session["user_id"]
    is_admin = session.get("user_role") == "admin"

    from models.task_model import delete_task as delete_task_model
    
    delete_task_model(task_id, user_id=user_id, is_admin=is_admin)

    flash("Task deleted.", "info")
    return redirect(url_for("task.list_tasks"))


# Make the endpoint name match what we used in templates (delete_task)
delete_task = delete_task_route


@task_bp.route("/<int:task_id>")
@login_required
def task_details(task_id):
    user_id = session["user_id"]
    is_admin = session.get("user_role") == "admin"
    task = get_task(task_id, user_id=user_id, is_admin=is_admin)
    if not task:
        abort(404)
    return render_template("task_details.html", task=task)


@task_bp.route("/search")
@login_required
def search():
    user_id = session["user_id"]
    categories = get_all_categories()

    filters = {
        "title": request.args.get("title", "").strip() or None,
        "category_id": request.args.get("category_id") or None,
        "priority": request.args.get("priority") or None,
        "from_date": request.args.get("from_date") or None,
        "to_date": request.args.get("to_date") or None,
    }

    if filters["category_id"]:
        filters["category_id"] = int(filters["category_id"])

    tasks = search_tasks(user_id, filters)
    return render_template("search.html", categories=categories, tasks=tasks)
