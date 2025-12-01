from flask import Blueprint, render_template, request, redirect, url_for, flash, session
from models.user_model import create_user, check_user_credentials, get_user_by_id
from utils.validators import validate_register_form, validate_login_form

auth_bp = Blueprint("auth", __name__, url_prefix="/auth")


@auth_bp.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        errors = validate_login_form(request.form)
        if errors:
            for e in errors.values():
                flash(e, "danger")
            return render_template("login.html")

        username = request.form["username"].strip()
        password = request.form["password"]

        user = check_user_credentials(username, password)
        if user:
            session["user_id"] = user["id"]
            session["username"] = user["username"]
            session["user_role"] = user["role"]
            flash("Logged in successfully.", "success")
            return redirect(url_for("dashboard.index"))
        else:
            flash("Invalid username or password.", "danger")

    return render_template("login.html")


@auth_bp.route("/logout")
def logout():
    session.clear()
    flash("You have been logged out.", "info")
    return redirect(url_for("auth.login"))


@auth_bp.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        errors = validate_register_form(request.form)
        if errors:
            for e in errors.values():
                flash(e, "danger")
            return render_template("register.html")

        username = request.form["username"].strip()
        password = request.form["password"]

        try:
            create_user(username, password, role="user")
            flash("Account created. You can now log in.", "success")
            return redirect(url_for("auth.login"))
        except Exception:
            flash("Username already exists or error creating user.", "danger")

    return render_template("register.html")
