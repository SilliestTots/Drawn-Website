from flask import Blueprint, render_template, redirect, url_for, flash, request
from flask_login import login_required, current_user
from app.models import db, User
from werkzeug.security import generate_password_hash

# ----------------------------
# Blueprint for admin pages
# ----------------------------
admin_bp = Blueprint("admin_bp", __name__, url_prefix="/admin")


# ----------------------------
# ADMIN DASHBOARD
# ----------------------------
@admin_bp.route("/")
@login_required
def admin_dashboard():
    """Admin main dashboard showing all users."""
    if current_user.role != "Admin":
        flash("Access denied.", "error")
        return redirect(url_for("general_bp.home"))

    all_users = User.query.all()
    return render_template("admin/dashboard.html", users=all_users)


@admin_bp.route('/manage_users')
@login_required
def manage_users():
    """List all users and provide management actions (Admin only)."""
    if current_user.role != "Admin":
        flash("Access denied.", "error")
        return redirect(url_for("general_bp.home"))

    users = User.query.all()
    return render_template('admin/manage_users.html', users=users)


# ----------------------------
# REGISTER OTHER ADMINS
# ----------------------------
@admin_bp.route("/register_admin", methods=["GET", "POST"])
@login_required
def register_admin():
    """Register a new admin (accessible only by existing admins)."""
    if current_user.role != "Admin":
        flash("Access denied.", "error")
        return redirect(url_for("general_bp.home"))

    if request.method == "POST":
        name = request.form.get("name")
        email = request.form.get("email")
        password = request.form.get("password")

        # ----- VALIDATION -----
        if not name or not email or not password:
            flash("All fields are required.", "error")
            return redirect(url_for("admin_bp.register_admin"))

        if User.query.filter_by(email=email).first():
            flash("Email already exists.", "error")
            return redirect(url_for("admin_bp.register_admin"))

        # ----- CREATE NEW ADMIN -----
        new_admin = User(
            name=name,
            email=email,
            role="Admin",
            password=generate_password_hash(password)
        )
        db.session.add(new_admin)
        db.session.commit()

        flash("New admin registered successfully!", "success")
        return redirect(url_for("admin_bp.admin_dashboard"))

    return render_template("admin/register_admin.html")

# ----------------------------
# MANAGE USER ACCOUNTS
# ----------------------------
@admin_bp.route("/suspend/<int:user_id>")
@login_required
def suspend_user(user_id):
    if current_user.role != "Admin":
        flash("Access denied.", "error")
        return redirect(url_for("general_bp.home"))

    user = User.query.get_or_404(user_id)
    user.status = "suspended"
    db.session.commit()

    flash(f"{user.name} has been suspended.", "warning")
    return redirect(url_for("admin_bp.admin_dashboard"))


@admin_bp.route("/ban/<int:user_id>")
@login_required
def ban_user(user_id):
    if current_user.role != "Admin":
        flash("Access denied.", "error")
        return redirect(url_for("general_bp.home"))

    user = User.query.get_or_404(user_id)
    user.status = "banned"
    db.session.commit()

    flash(f"{user.name} has been permanently banned.", "danger")
    return redirect(url_for("admin_bp.admin_dashboard"))


@admin_bp.route("/unban/<int:user_id>")
@login_required
def unban_user(user_id):
    if current_user.role != "Admin":
        flash("Access denied.", "error")
        return redirect(url_for("general_bp.home"))

    user = User.query.get_or_404(user_id)
    user.status = "active"
    db.session.commit()

    flash(f"{user.name} has been reactivated.", "success")
    return redirect(url_for("admin_bp.admin_dashboard"))


@admin_bp.route('/edit/<int:user_id>', methods=['GET', 'POST'])
@login_required
def edit_user(user_id):
    """Edit a user's details (Admin only)."""
    if current_user.role != "Admin":
        flash("Access denied.", "error")
        return redirect(url_for("general_bp.home"))

    user = User.query.get_or_404(user_id)

    if request.method == 'POST':
        name = request.form.get('name')
        email = request.form.get('email')
        if not name or not email:
            flash('Please fill out all fields (name and email).', 'error')
            return redirect(url_for('admin_bp.edit_user', user_id=user.id))

        # basic uniqueness check for email
        existing = User.query.filter_by(email=email).first()
        if existing and existing.id != user.id:
            flash('Email already in use by another account.', 'error')
            return redirect(url_for('admin_bp.edit_user', user_id=user.id))

        user.name = name
        user.email = email
        db.session.commit()

        flash('User updated successfully.', 'success')
        return redirect(url_for('admin_bp.admin_dashboard'))

    return render_template('admin/edit_user.html', user=user)