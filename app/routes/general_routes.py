# ============================================
# GENERAL ROUTES — Drawn Web Project
# ============================================

from flask import Blueprint, render_template, redirect, url_for, flash, request
from flask_login import login_user, logout_user, login_required, current_user
from werkzeug.security import generate_password_hash, check_password_hash
from app.models import db, User

# --------------------------------------------
# BLUEPRINT INITIALIZATION
# --------------------------------------------
general_bp = Blueprint('general_bp', __name__, template_folder='../templates')

# ============================================
# HOME PAGE
# ============================================
@general_bp.route("/")
def home():
    """Render the homepage."""
    return render_template("home.html")


# ============================================
# REGISTER USER
# ============================================
@general_bp.route("/register", methods=["GET", "POST"])
def register():
    """
    Register a new user (Admin / Artist / Client).
    Validates input, prevents duplicate emails,
    and stores hashed password in the database.
    """
    if current_user.is_authenticated:
        return redirect(url_for("general_bp.home"))

    if request.method == "POST":
        name = request.form.get("name")
        email = request.form.get("email")
        password = request.form.get("password")
        role = request.form.get("role")

        # --- VALIDATION ---
        if not name or not email or not password or not role:
            flash("Please fill out all fields.", "error")
            return redirect(url_for("general_bp.register"))

        if User.query.filter_by(email=email).first():
            flash("Email already registered.", "error")
            return redirect(url_for("general_bp.register"))

        # --- CREATE USER ---
        new_user = User(
            name=name,
            email=email,
            role=role,
            password=generate_password_hash(password)
        )
        db.session.add(new_user)
        db.session.commit()

        flash("Registration successful!", "success")
        return redirect(url_for("general_bp.login"))

    return render_template("register.html")


# ============================================
# LOGIN USER
# ============================================
@general_bp.route('/login', methods=['GET', 'POST'])
def login():
    if current_user.is_authenticated:
        flash("You're already logged in.", "info")
        # Redirect based on role
        if current_user.role == 'Admin':
            return redirect(url_for('admin_bp.admin_dashboard'))
        elif current_user.role == 'Artist':
            return redirect(url_for('artist_bp.artist_dashboard'))
        else:
            return redirect(url_for('client_bp.client_dashboard'))

    if request.method == 'POST':
        email = request.form.get('email')
        password = request.form.get('password')

        user = User.query.filter_by(email=email).first()
        if user and check_password_hash(user.password, password):
            login_user(user)
            flash('Logged in successfully!', 'success')
            # Redirect based on role
            if user.role == 'Admin':
                return redirect(url_for('admin_bp.admin_dashboard'))
            elif user.role == 'Artist':
                return redirect(url_for('artist_bp.artist_dashboard'))
            else:
                return redirect(url_for('client_bp.client_dashboard'))
        else:
            flash('Invalid email or password.', 'danger')
            return redirect(url_for('general_bp.login'))

    return render_template('login.html')



# ============================================
# LOGOUT USER
# ============================================
@general_bp.route("/logout")
@login_required
def logout():
    """Logout the current user and redirect to homepage."""
    logout_user()
    flash("Logged out successfully.", "success")
    return redirect(url_for("general_bp.home"))


# ============================================
# TEST ROUTE (for debugging blueprint)
# ============================================
@general_bp.route("/test")
def test():
    return "General blueprint is working!"

# --------------------------------------------
# BROWSE ARTISTS PAGE (public)
# --------------------------------------------
@general_bp.route('/browse-artists')
def browse_artists():
    # Temporary placeholder artists data
    artists = [
        {"name": "Aiko Tanaka", "artstyle": "Watercolor", "profile_url": "#", "avatar": "default_profile.jpg"},
        {"name": "Liam Chen", "artstyle": "Digital", "profile_url": "#", "avatar": "default_profile.jpg"},
        {"name": "Sofia Rivera", "artstyle": "Oil Painting", "profile_url": "#", "avatar": "default_profile.jpg"},
        {"name": "Noah Kim", "artstyle": "Sketch", "profile_url": "#", "avatar": "default_profile.jpg"}
    ]
    return render_template("browse_artists.html", artists=artists)


