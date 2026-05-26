"""
Link-in-Bio Builder — Flask school final project.
Create mini profile pages with links and AI-enhanced bios.
"""

import re
from pathlib import Path

from flask import Flask, flash, redirect, render_template, request, session, url_for

from ai_service import generate_bio
from models import BioLink, BioPage, db

BASE_DIR = Path(__file__).resolve().parent

app = Flask(__name__)
app.config["SECRET_KEY"] = "dev-link-in-bio-change-in-production"
app.config["SQLALCHEMY_DATABASE_URI"] = f"sqlite:///{BASE_DIR / 'linkbio.db'}"
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False

db.init_app(app)

URL_PATTERN = re.compile(r"^https?://", re.IGNORECASE)


def validate_page_form(title, bio):
    """Return dict of field -> error message."""
    errors = {}
    if not title or not title.strip():
        errors["title"] = "Page title is required."
    if not bio or not bio.strip():
        errors["bio"] = "Bio is required."
    return errors


def validate_link_form(title, url):
    """Return dict of field -> error message."""
    errors = {}
    if not title or not title.strip():
        errors["link_title"] = "Link title is required."
    if not url or not url.strip():
        errors["url"] = "URL is required."
    elif not URL_PATTERN.match(url.strip()):
        errors["url"] = "URL must start with http:// or https://"
    return errors


def seed_sample_data():
    """Add 2–3 sample pages if the database is empty."""
    if BioPage.query.count() > 0:
        return

    samples = [
        {
            "title": "Alex Rivera",
            "bio": "Computer science student who loves open source and coffee.",
            "profile_image_url": "https://api.dicebear.com/7.x/avataaars/svg?seed=Alex",
            "ai_bio": "CS student & open-source enthusiast. Explore my projects and socials below.",
            "links": [
                ("GitHub", "https://github.com", "Work", 1),
                ("Instagram", "https://instagram.com", "Social", 2),
                ("Portfolio", "https://example.com", "Projects", 3),
            ],
        },
        {
            "title": "Maya Chen",
            "bio": "Designer & illustrator sharing art and music playlists.",
            "profile_image_url": "https://api.dicebear.com/7.x/avataaars/svg?seed=Maya",
            "ai_bio": None,
            "links": [
                ("Behance", "https://behance.net", "Work", 1),
                ("YouTube", "https://youtube.com", "Music", 2),
                ("Spotify", "https://open.spotify.com", "Music", 3),
            ],
        },
        {
            "title": "Jordan Lee",
            "bio": "Fitness coach | helping you move better every day.",
            "profile_image_url": "",
            "ai_bio": "Your daily dose of movement motivation — links to programs & socials inside.",
            "links": [
                ("TikTok", "https://tiktok.com", "Social", 1),
                ("Booking", "https://calendly.com", "Work", 2),
            ],
        },
    ]

    for data in samples:
        page = BioPage(
            title=data["title"],
            bio=data["bio"],
            profile_image_url=data["profile_image_url"] or None,
            ai_bio=data["ai_bio"],
        )
        db.session.add(page)
        db.session.flush()

        for title, url, category, order in data["links"]:
            db.session.add(
                BioLink(
                    page_id=page.id,
                    title=title,
                    url=url,
                    category=category,
                    display_order=order,
                )
            )

    db.session.commit()


@app.route("/")
def index():
    """Home page with app explanation."""
    return render_template("index.html")


@app.route("/items")
def items_list():
    """List all link-in-bio pages."""
    pages = BioPage.query.order_by(BioPage.created_at.desc()).all()
    return render_template("items.html", pages=pages)


@app.route("/items/new", methods=["GET", "POST"])
def items_new():
    """Create a new bio page."""
    form = {
        "title": "",
        "bio": "",
        "profile_image_url": "",
    }
    errors = {}

    if request.method == "POST":
        form["title"] = request.form.get("title", "")
        form["bio"] = request.form.get("bio", "")
        form["profile_image_url"] = request.form.get("profile_image_url", "")

        errors = validate_page_form(form["title"], form["bio"])

        if not errors:
            page = BioPage(
                title=form["title"].strip(),
                bio=form["bio"].strip(),
                profile_image_url=form["profile_image_url"].strip() or None,
            )
            db.session.add(page)
            db.session.commit()
            flash("Your link-in-bio page was created!", "success")
            return redirect(url_for("items_detail", id=page.id))

    return render_template("new_item.html", form=form, errors=errors)


@app.route("/items/<int:id>")
def items_detail(id):
    """Public detail page for one bio page."""
    page = BioPage.query.get_or_404(id)
    grouped_links = page.links_by_category()
    ai_variants = session.pop("ai_variants", None) or []
    return render_template(
        "detail.html",
        page=page,
        grouped_links=grouped_links,
        link_form={"link_title": "", "url": "", "category": "", "display_order": "0"},
        link_errors={},
        ai_variants=ai_variants,
    )


@app.route("/items/<int:id>/links/new", methods=["POST"])
def links_new(id):
    """Add a new link to an existing page."""
    page = BioPage.query.get_or_404(id)

    link_form = {
        "link_title": request.form.get("link_title", ""),
        "url": request.form.get("url", ""),
        "category": request.form.get("category", ""),
        "display_order": request.form.get("display_order", "0"),
    }
    link_errors = validate_link_form(link_form["link_title"], link_form["url"])

    if link_errors:
        grouped_links = page.links_by_category()
        return render_template(
            "detail.html",
            page=page,
            grouped_links=grouped_links,
            link_form=link_form,
            link_errors=link_errors,
            ai_variants=[],
        )

    try:
        order = int(link_form["display_order"] or 0)
    except ValueError:
        order = 0

    link = BioLink(
        page_id=page.id,
        title=link_form["link_title"].strip(),
        url=link_form["url"].strip(),
        category=link_form["category"].strip() or None,
        display_order=order,
    )
    db.session.add(link)
    db.session.commit()
    flash("Link added successfully!", "success")
    return redirect(url_for("items_detail", id=page.id))


@app.route("/ai/action", methods=["POST"])
def ai_action():
    """Generate or improve bio/tagline with AI and save to page."""
    page_id = request.form.get("page_id", type=int)
    style = request.form.get("style", "professional")

    if style not in ("short", "professional", "fun"):
        style = "professional"

    page = BioPage.query.get_or_404(page_id)
    result = generate_bio(page.title, page.bio, style)

    page.ai_bio = result["primary"]
    db.session.commit()

    session["ai_variants"] = result.get("variants", [])
    flash("AI tagline generated and saved!", "success")
    return redirect(url_for("items_detail", id=page.id))


with app.app_context():
    db.create_all()
    seed_sample_data()


if __name__ == "__main__":
    app.run(debug=True, port=5000)
