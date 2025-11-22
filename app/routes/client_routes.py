from flask import Blueprint, render_template, redirect, url_for, flash, request
from flask_login import login_required, current_user
from app.models import db, User, Commission, Order
from werkzeug.utils import secure_filename
import os

# ----------------------------
# Blueprint for client pages
# ----------------------------
client_bp = Blueprint("client_bp", __name__, url_prefix="/client")


# ----------------------------
# CLIENT DASHBOARD
# ----------------------------
@client_bp.route("/")
@login_required
def client_dashboard():
    """Render client dashboard showing posted commissions and orders."""
    if current_user.role != "Client":
        flash("Access denied.", "error")
        return redirect(url_for("general_bp.home"))

    commissions = current_user.commissions_posted
    orders = current_user.orders
    return render_template("client/dashboard.html", commissions=commissions, orders=orders)


# ----------------------------
# VIEW PROFILE
# ----------------------------
@client_bp.route("/profile")
@login_required
def client_profile():
    """Render client profile page."""
    if current_user.role != "Client":
        flash("Access denied.", "error")
        return redirect(url_for("general_bp.home"))

    return render_template("client/profile.html", user=current_user)


# ----------------------------
# EDIT PROFILE
# ----------------------------
@client_bp.route("/edit_profile", methods=["GET", "POST"])
@login_required
def edit_client_profile():
    """Edit client profile information."""
    if current_user.role != "Client":
        flash("Access denied.", "error")
        return redirect(url_for("general_bp.home"))

    if request.method == "POST":
        name = request.form.get("name")
        bio = request.form.get("bio")
        contact = request.form.get("contact")
        pronouns = request.form.get("pronouns")

        # ----- VALIDATION -----
        if not name:
            flash("Name is required.", "error")
            return redirect(url_for("client_bp.edit_client_profile"))

        # ----- UPDATE USER TEXT FIELDS -----
        current_user.name = name
        current_user.bio = bio
        current_user.contact = contact
        current_user.pronouns = pronouns

        # ============================================
        # PROFILE PHOTO UPLOAD
        # ============================================
        if "profile_photo" in request.files:
            photo = request.files["profile_photo"]
            if photo.filename != "":
                filename = secure_filename(photo.filename)
                upload_path = os.path.join("app", "static", "uploads", filename)
                photo.save(upload_path)
                current_user.profile_photo = f"uploads/{filename}"

        # ============================================
        # COVER PHOTO UPLOAD  <-- NEW PART
        # ============================================
        if "cover_photo" in request.files:
            cover = request.files["cover_photo"]
            if cover.filename != "":
                filename = secure_filename(cover.filename)
                upload_path = os.path.join("app", "static", "uploads", filename)
                cover.save(upload_path)
                current_user.cover_photo = f"uploads/{filename}"

        # Save everything
        db.session.commit()

        flash("Profile updated successfully!", "success")
        return redirect(url_for("client_bp.client_profile"))

    return render_template("client/edit_profile.html", user=current_user)

# ============================================
# COMMISSIONS ROUTES
# ============================================

@client_bp.route('/commissions')
def commissions():
    # Fetch commissions from DB
    sample_commissions = Commission.query.all()
    return render_template('client/commissions.html', commissions=sample_commissions)


@client_bp.route('/commission/new', methods=['GET', 'POST'])
@login_required
def commission_form():
    if current_user.role != 'Client':
        flash("Only clients can request commissions.", "error")
        return redirect(url_for('general_bp.home'))

    if request.method == 'POST':
        title = request.form.get('title')
        description = request.form.get('description')
        preferred_artist = request.form.get('preferred_artist')
        deadline = request.form.get('deadline')

        if not title or not description:
            flash("Please fill in all required fields.", "error")
            return redirect(url_for('client_bp.commission_form'))

        # Create new commission
        new_commission = Commission(
            title=title,
            description=description,
            client_id=current_user.id,
            artist_id=preferred_artist if preferred_artist else None,
            deadline=deadline
        )
        db.session.add(new_commission)
        db.session.commit()

        flash("Your commission request has been submitted!", "success")
        return redirect(url_for('client_bp.commissions'))

    # Fetch artists for dropdown selection
    artists = User.query.filter_by(role='Artist').all()
    return render_template('client/commission_form.html', artists=artists)

