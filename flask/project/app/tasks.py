"""Tasks blueprint: list, create, edit, toggle, delete (modules 02, 04, 05, 07)."""
from flask import Blueprint, abort, flash, g, redirect, render_template, request, url_for

from app import db
from app.auth import login_required
from app.models import Task

bp = Blueprint("tasks", __name__, url_prefix="/tasks")


def get_own_task(task_id):
    """Fetch a task and verify it belongs to the current user (404 otherwise)."""
    task = db.get_or_404(Task, task_id)
    if task.user_id != g.user.id:
        abort(404)   # 404, not 403 — don't reveal that the task exists
    return task


@bp.route("/")
@login_required
def task_list():
    tasks = db.session.scalars(
        db.select(Task)
        .filter_by(user_id=g.user.id)
        .order_by(Task.done, Task.created_at.desc())
    ).all()
    return render_template("tasks/list.html", tasks=tasks)


@bp.route("/new", methods=["GET", "POST"])
@login_required
def create_task():
    if request.method == "POST":
        title = request.form.get("title", "").strip()
        if not title:
            flash("Title is required.", "error")
        else:
            db.session.add(Task(title=title, owner=g.user))
            db.session.commit()
            flash("Task created.", "success")
            return redirect(url_for("tasks.task_list"))   # Post/Redirect/Get
    return render_template("tasks/form.html", task=None)


@bp.route("/<int:task_id>/edit", methods=["GET", "POST"])
@login_required
def edit_task(task_id):
    task = get_own_task(task_id)
    if request.method == "POST":
        title = request.form.get("title", "").strip()
        if not title:
            flash("Title is required.", "error")
        else:
            task.title = title
            db.session.commit()
            flash("Task updated.", "success")
            return redirect(url_for("tasks.task_list"))
    return render_template("tasks/form.html", task=task)


@bp.route("/<int:task_id>/toggle", methods=["POST"])
@login_required
def toggle_task(task_id):
    task = get_own_task(task_id)
    task.done = not task.done
    db.session.commit()
    flash("Marked done." if task.done else "Marked not done.", "success")
    return redirect(url_for("tasks.task_list"))


@bp.route("/<int:task_id>/delete", methods=["POST"])
@login_required
def delete_task(task_id):
    task = get_own_task(task_id)
    db.session.delete(task)
    db.session.commit()
    flash("Task deleted.", "success")
    return redirect(url_for("tasks.task_list"))
