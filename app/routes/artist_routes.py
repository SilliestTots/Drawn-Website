from flask import Blueprint, render_template, redirect, url_for, flash, request
from flask_login import login_required, current_user
from app.models import db, User, Artwork, Commission, Order
from werkzeug.utils import secure_filename
import os

# ----------------------------
# Blueprint for artist pages
# ----------------------------
artist_bp = Blueprint("artist_bp", __name__, url_prefix="/artist")


# ----------------------------
# ARTIST DASHBOARD
# ----------------------------
@artist_bp.route("/dashboard", methods=["GET", "POST"])
@login_required
def artist_dashboard():
    if current_user.role != "Artist":
        flash("Access denied.", "error")
        return redirect(url_for("general_bp.home"))

    artworks = Artwork.query.filter_by(artist_id=current_user.id).all()
    commissions = Commission.query.filter_by(artist_id=current_user.id).all()
    orders = Order.query.join(Order.artwork).filter(Artwork.artist_id == current_user.id).all()

    return render_template(
        "artist/dashboard.html",
        artworks=artworks,
        commissions=commissions,
        orders=orders
    )


# ----------------------------
# VIEW PROFILE
# ----------------------------
@artist_bp.route("/profile")
@login_required
def artist_profile():
    """Render artist profile page."""
    if current_user.role != "Artist":
        flash("Access denied.", "error")
        return redirect(url_for("general_bp.home"))

    return render_template("artist/profile.html", user=current_user)


# --------------------------------
# EDIT ARTIST PROFILE
# --------------------------------
@artist_bp.route("/edit_profile", methods=["GET", "POST"])
@login_required
def edit_artist_profile():
    if current_user.role != "Artist":
        flash("Access denied.", "error")
        return redirect(url_for("general_bp.home"))

    if request.method == "POST":
        name = request.form.get("name")
        bio = request.form.get("bio")
        pronouns = request.form.get("pronouns")
        contact = request.form.get("contact")

        if not name:
            flash("Name is required.", "error")
            return redirect(url_for("artist_bp.edit_artist_profile"))

        current_user.name = name
        current_user.bio = bio
        current_user.pronouns = pronouns
        current_user.contact = contact

        # -------------------------
        # PROFILE PHOTO UPLOAD
        # -------------------------
        if "profile_photo" in request.files:
            photo = request.files["profile_photo"]
            if photo.filename != "":
                filename = secure_filename(photo.filename)
                upload_path = os.path.join("app", "static", "uploads", filename)
                photo.save(upload_path)
                current_user.profile_photo = f"uploads/{filename}"

        # -------------------------
        # COVER PHOTO UPLOAD
        # -------------------------
        if "cover_photo" in request.files:
            cover = request.files["cover_photo"]
            if cover.filename != "":
                filename = secure_filename(cover.filename)
                upload_path = os.path.join("app", "static", "uploads", filename)
                cover.save(upload_path)
                current_user.cover_photo = f"uploads/{filename}"

        db.session.commit()
        flash("Profile updated successfully!", "success")
        return redirect(url_for("artist_bp.artist_profile"))

    return render_template("artist/edit_profile.html", user=current_user)

@artist_bp.route("/upload_artwork", methods=["GET", "POST"])
@login_required
def upload_artwork():
    if current_user.role != "Artist":
        flash("Access denied.", "error")
        return redirect(url_for("general_bp.home"))

    if request.method == "POST":
        title = request.form.get("title")
        description = request.form.get("description")
        price = request.form.get("price")
        image = request.files.get("image")

        if not title or not price or not image:
            flash("Title, price, and image are required.", "error")
            return redirect(url_for("artist_bp.upload_artwork"))

        filename = secure_filename(image.filename)
        upload_path = os.path.join("app", "static", "uploads", filename)
        image.save(upload_path)

        new_artwork = Artwork(
            title=title,
            description=description,
            price=float(price),
            image=f"uploads/{filename}",
            artist_id=current_user.id
        )
        db.session.add(new_artwork)
        db.session.commit()

        flash("Artwork uploaded successfully!", "success")
        return redirect(url_for("artist_bp.artist_dashboard"))

    return render_template("artist/upload_artwork.html")

@artist_bp.route("/my_artworks")
@login_required
def my_artworks():
    """Display all artworks uploaded by the logged-in artist."""
    if current_user.role != "Artist":
        flash("Access denied.", "error")
        return redirect(url_for("general_bp.home"))

    # Fetch artworks for the current artist
    artworks = Artwork.query.filter_by(artist_id=current_user.id).all()

    return render_template("artist/artworks.html", artworks=artworks)

    
