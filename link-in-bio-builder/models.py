"""Database models for Link-in-Bio Builder."""

from datetime import datetime, timezone

from flask_sqlalchemy import SQLAlchemy

db = SQLAlchemy()


class BioPage(db.Model):
    """A public mini profile / link-in-bio page."""

    __tablename__ = "bio_pages"

    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(120), nullable=False)
    bio = db.Column(db.Text, nullable=False)
    profile_image_url = db.Column(db.String(500), nullable=True)
    ai_bio = db.Column(db.Text, nullable=True)
    created_at = db.Column(
        db.DateTime, default=lambda: datetime.now(timezone.utc), nullable=False
    )

    links = db.relationship(
        "BioLink",
        backref="page",
        lazy=True,
        cascade="all, delete-orphan",
        order_by="BioLink.display_order",
    )

    def links_by_category(self):
        """Group links by category for the detail template."""
        grouped = {}
        for link in sorted(self.links, key=lambda x: (x.display_order, x.id)):
            key = link.category.strip() if link.category else "Other"
            grouped.setdefault(key, []).append(link)
        return grouped


class BioLink(db.Model):
    """A single outbound link on a bio page."""

    __tablename__ = "bio_links"

    id = db.Column(db.Integer, primary_key=True)
    page_id = db.Column(db.Integer, db.ForeignKey("bio_pages.id"), nullable=False)
    title = db.Column(db.String(120), nullable=False)
    url = db.Column(db.String(500), nullable=False)
    category = db.Column(db.String(50), nullable=True)
    display_order = db.Column(db.Integer, default=0, nullable=False)
