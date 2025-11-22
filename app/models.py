# ============================================
# MODELS.PY — Drawn Web Project
# ============================================

from flask_sqlalchemy import SQLAlchemy
from datetime import datetime
from flask_login import UserMixin

db = SQLAlchemy()


# =======================================================
# USER TABLE
# =======================================================
class User(db.Model, UserMixin):
    """
    User model
    Roles: Admin / Artist / Client
    Handles profile info, relationships, and specialized fields.
    """
    __tablename__ = 'users'

    # --- Identity ---
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(150), nullable=False)
    email = db.Column(db.String(150), unique=True, nullable=False)
    password = db.Column(db.String(200), nullable=False)
    role = db.Column(db.String(50), nullable=False)  # Admin / Artist / Client
    # inside User class
    status = db.Column(db.String(50), default='Active')  # Active / Suspended / Banned

    # --- General Profile Info ---
    profile_photo = db.Column(
        db.String(255), 
        default='app/static/uploads/defaults/default_profile.jpg'
    )
    cover_photo = db.Column(
        db.String(255), 
        default='app/static/uploads/defaults/default_cover.jpg'
    )
    bio = db.Column(db.Text)
    contact = db.Column(db.String(100))
    pronouns = db.Column(db.String(50))
    join_date = db.Column(db.DateTime, default=datetime.utcnow)

    # --- Artist-Specific Info ---
    artstyle = db.Column(db.String(150))
    social_links = db.Column(db.String(255))

    # --- Relationships ---
    artworks = db.relationship('Artwork', backref='artist', lazy=True)
    orders = db.relationship('Order', backref='buyer', lazy=True)

    commissions_posted = db.relationship(
        'Commission',
        backref='client',
        lazy=True,
        foreign_keys='Commission.client_id'
    )

    commissions_taken = db.relationship(
        'Commission',
        backref='artist_comm',
        lazy=True,
        foreign_keys='Commission.artist_id'
    )

    reports_made = db.relationship(
        'Report',
        backref='reporter',
        lazy=True,
        foreign_keys='Report.reporter_id'
    )

    reports_received = db.relationship(
        'Report',
        backref='target',
        lazy=True,
        foreign_keys='Report.target_id'
    )

    def __repr__(self):
        return f"<User {self.name} ({self.role})>"

# =======================================================
# ARTWORK TABLE
# =======================================================
class Artwork(db.Model):
    """
    Artwork posted by artists.
    Includes image path, price, artist owner.
    """
    __tablename__ = 'artworks'

    id = db.Column(db.Integer, primary_key=True)

    # --- Artwork Info ---
    title = db.Column(db.String(200), nullable=False)
    description = db.Column(db.Text)
    price = db.Column(db.Float, nullable=False)
    image = db.Column(db.String(255), nullable=False)  # File path to artwork

    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    # --- Artist Reference ---
    artist_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)

    def __repr__(self):
        return f"<Artwork {self.title} by Artist {self.artist_id}>"


# =======================================================
# ORDER TABLE
# =======================================================
class Order(db.Model):
    """
    Purchases made by buyers.
    Each order references an artwork and a buyer.
    """
    __tablename__ = 'orders'

    id = db.Column(db.Integer, primary_key=True)

    # --- Foreign Keys ---
    buyer_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    artwork_id = db.Column(db.Integer, db.ForeignKey('artworks.id'), nullable=False)

    # --- Order Details ---
    quantity = db.Column(db.Integer, default=1)
    total_price = db.Column(db.Float, nullable=False)  # Calculated externally
    status = db.Column(db.String(50), default='Pending')  # Pending / Completed / Cancelled

    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    # Artwork relationship (reverse)
    artwork = db.relationship('Artwork', backref='orders', lazy=True)

    def __repr__(self):
        return f"<Order {self.id} - Buyer {self.buyer_id}>"


# =======================================================
# COMMISSION TABLE
# =======================================================
class Commission(db.Model):
    """
    Commission requests created by clients.
    Artists may accept these.
    """
    __tablename__ = 'commissions'

    id = db.Column(db.Integer, primary_key=True)

    # --- Commission Details ---
    title = db.Column(db.String(200), nullable=False)
    description = db.Column(db.Text, nullable=False)
    budget = db.Column(db.Float, nullable=False)
    deadline = db.Column(db.DateTime, nullable=False)
    status = db.Column(db.String(50), default='Pending')  # Pending / Accepted / In Progress / Completed

    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    # --- User References ---
    artist_id = db.Column(db.Integer, db.ForeignKey('users.id'))  # Artist who accepted
    client_id = db.Column(db.Integer, db.ForeignKey('users.id'))  # Client who created it

    def __repr__(self):
        return f"<Commission {self.title}>"


# =======================================================
# REPORT TABLE
# =======================================================
class Report(db.Model):
    """
    Reports filed to address harmful behavior.
    One user reports another.
    """
    __tablename__ = 'reports'

    id = db.Column(db.Integer, primary_key=True)

    # --- Report Info ---
    reason = db.Column(db.Text, nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    # --- User References ---
    reporter_id = db.Column(db.Integer, db.ForeignKey('users.id'))
    target_id = db.Column(db.Integer, db.ForeignKey('users.id'))

    def __repr__(self):
        return f"<Report {self.id}>"
