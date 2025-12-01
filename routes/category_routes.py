from flask import Blueprint, render_template, request, redirect, url_for, flash
from utils.decorators import admin_required
from models.category_model import create_category, get_all_categories

category_bp = Blueprint("category", __name__, url_prefix="/categories")


@category_bp.route("/")
@admin_required
def manage_categories():
    categories = get_all_categories()
    return render_template("manage_categories.html", categories=categories)


@category_bp.route("/add", methods=["GET", "POST"])
@admin_required
def add_category():
    if request.method == "POST":
        name = request.form["name"].strip()
        description = request.form.get("description", "").strip()
        if not name:
            flash("Category name is required.", "danger")
            return render_template("add_category.html")
        create_category(name, description)
        flash("Category created.", "success")
        return redirect(url_for("category.manage_categories"))
    return render_template("add_category.html")
