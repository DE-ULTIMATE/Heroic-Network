import os
from datetime import datetime, timezone
from uuid import uuid4
from pathlib import Path
from functools import wraps
from decimal import Decimal, InvalidOperation

from flask import Flask, render_template, request, redirect, url_for, flash, abort
from flask_login import LoginManager, UserMixin, current_user, login_required, login_user, logout_user
from flask_sqlalchemy import SQLAlchemy
from flask_wtf.csrf import CSRFProtect
from werkzeug.security import generate_password_hash, check_password_hash
from werkzeug.utils import secure_filename
from sqlalchemy import or_
from dotenv import load_dotenv

ROOT = Path(__file__).resolve().parent
load_dotenv(ROOT / ".env")
(ROOT / "instance").mkdir(exist_ok=True)

app = Flask(__name__)
app.config.update(
    SECRET_KEY=os.environ.get("SECRET_KEY", "dev-only-replace-before-production"),
    SQLALCHEMY_DATABASE_URI=os.environ.get("DATABASE_URL", f"sqlite:///{ROOT / 'instance' / 'heroic_network.db'}"),
    SQLALCHEMY_TRACK_MODIFICATIONS=False,
    SESSION_COOKIE_HTTPONLY=True,
    SESSION_COOKIE_SAMESITE="Lax",
    SESSION_COOKIE_SECURE=os.environ.get("COOKIE_SECURE", "false").lower() == "true",
    MAX_CONTENT_LENGTH=5 * 1024 * 1024,
    UPLOAD_FOLDER=str(ROOT / "static" / "uploads"),
)
Path(app.config["UPLOAD_FOLDER"]).mkdir(parents=True, exist_ok=True)
db = SQLAlchemy(app)
CSRFProtect(app)
login = LoginManager(app)
login.login_view = "login"
login.login_message = "Sign in to continue."

CATEGORIES = ["Electronics", "Fashion", "Home & Living", "Education", "Services", "Sports & Outdoors", "Books & Media", "Other"]


class User(UserMixin, db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(90), nullable=False)
    email = db.Column(db.String(160), unique=True, nullable=False, index=True)
    password_hash = db.Column(db.String(255), nullable=False)
    role = db.Column(db.String(20), nullable=False, default="buyer")
    created_at = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc), nullable=False)

    def set_password(self, password):
        self.password_hash = generate_password_hash(password)

    def check_password(self, password):
        return check_password_hash(self.password_hash, password)


class Listing(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    owner_id = db.Column(db.Integer, db.ForeignKey("user.id"), nullable=False, index=True)
    title = db.Column(db.String(120), nullable=False)
    description = db.Column(db.Text, nullable=False)
    category = db.Column(db.String(50), nullable=False)
    price = db.Column(db.Numeric(12, 2), nullable=False)
    location = db.Column(db.String(100), nullable=False)
    image_filename = db.Column(db.String(180))
    status = db.Column(db.String(20), default="pending", nullable=False, index=True)
    created_at = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc), nullable=False)
    seller = db.relationship("User", backref="listings")


class Message(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    sender_id = db.Column(db.Integer, db.ForeignKey("user.id"), nullable=False)
    recipient_id = db.Column(db.Integer, db.ForeignKey("user.id"), nullable=False)
    listing_id = db.Column(db.Integer, db.ForeignKey("listing.id"))
    body = db.Column(db.String(2000), nullable=False)
    created_at = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc), nullable=False)
    sender = db.relationship("User", foreign_keys=[sender_id])
    recipient = db.relationship("User", foreign_keys=[recipient_id])
    listing = db.relationship("Listing")


@login.user_loader
def load_user(user_id):
    return db.session.get(User, int(user_id))


@app.context_processor
def shell():
    unread = 0
    if current_user.is_authenticated:
        unread = Message.query.filter_by(recipient_id=current_user.id).count()
    return {"categories": CATEGORIES, "unread": unread, "year": datetime.now().year}


def roles_required(*allowed):
    def decorate(view):
        @wraps(view)
        @login_required
        def wrapped(*args, **kwargs):
            if current_user.role not in allowed:
                abort(403)
            return view(*args, **kwargs)
        return wrapped
    return decorate


@app.after_request
def security_headers(response):
    response.headers["X-Content-Type-Options"] = "nosniff"
    response.headers["X-Frame-Options"] = "DENY"
    response.headers["Referrer-Policy"] = "strict-origin-when-cross-origin"
    return response


def save_listing_image(upload):
    if upload is None or not upload.filename:
        return None
    safe_name = secure_filename(upload.filename)
    if "." not in safe_name:
        raise ValueError("Choose a JPG, PNG or WebP image.")
    extension = safe_name.rsplit(".", 1)[-1].lower()
    if extension not in {"jpg", "jpeg", "png", "webp"}:
        raise ValueError("Only JPG, PNG and WebP images are accepted.")
    stored_name = f"{uuid4().hex}.{extension}"
    upload.save(Path(app.config["UPLOAD_FOLDER"]) / stored_name)
    return stored_name


def remove_listing_image(filename):
    if filename:
        target = Path(app.config["UPLOAD_FOLDER"]) / filename
        if target.is_file():
            target.unlink()


@app.route("/")
def home():
    listings = Listing.query.filter_by(status="active").order_by(Listing.created_at.desc()).limit(8).all()
    return render_template("main.html", page="home", listings=listings)


@app.route("/marketplace")
def marketplace():
    q = (request.args.get("q") or "").strip()[:100]
    category = request.args.get("category", "")
    query = Listing.query.filter_by(status="active")
    if q:
        search = "%" + q + "%"
        query = query.filter(or_(Listing.title.ilike(search), Listing.description.ilike(search), Listing.location.ilike(search)))
    if category in CATEGORIES:
        query = query.filter_by(category=category)
    listings = query.order_by(Listing.created_at.desc()).all()
    return render_template("main.html", page="marketplace", listings=listings, q=q, selected_category=category)


@app.route("/register", methods=["GET", "POST"])
def register():
    if current_user.is_authenticated:
        return redirect(url_for("home"))
    if request.method == "POST":
        name = (request.form.get("name") or "").strip()
        email = (request.form.get("email") or "").strip().lower()
        password = request.form.get("password") or ""
        role = request.form.get("role", "buyer")
        if len(name) < 2 or len(name) > 90:
            flash("Enter your name (2 to 90 characters).", "error")
        elif "@" not in email or len(email) > 160:
            flash("Enter a valid email address.", "error")
        elif len(password) < 8:
            flash("Password must contain at least 8 characters.", "error")
        elif role not in {"buyer", "seller"}:
            flash("Choose a valid account type.", "error")
        elif User.query.filter_by(email=email).first():
            flash("That email address already has an account.", "error")
        else:
            admin_email = os.environ.get("HEROIC_ADMIN_EMAIL", "").strip().lower()
            user = User(name=name, email=email, role="admin" if admin_email and email == admin_email else role)
            user.set_password(password)
            db.session.add(user)
            db.session.commit()
            login_user(user)
            flash("Welcome to Heroic Network!", "success")
            return redirect(url_for("seller_dashboard" if user.role in {"seller", "admin"} else "home"))
    return render_template("main.html", page="register")


@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        email = (request.form.get("email") or "").strip().lower()
        user = User.query.filter_by(email=email).first()
        if user and user.check_password(request.form.get("password") or ""):
            login_user(user)
            flash("Welcome back.", "success")
            return redirect(url_for("seller_dashboard" if user.role in {"seller", "admin"} else "home"))
        flash("Email or password was not recognised.", "error")
    return render_template("main.html", page="login")


@app.post("/logout")
@login_required
def logout():
    logout_user()
    flash("You have signed out.", "success")
    return redirect(url_for("home"))


@app.route("/listing/new", methods=["GET", "POST"])
@roles_required("seller", "admin")
def new_listing():
    if request.method == "POST":
        try:
            price = Decimal(request.form.get("price", "0"))
        except InvalidOperation:
            price = Decimal("0")
        title = (request.form.get("title") or "").strip()
        description = (request.form.get("description") or "").strip()
        category = request.form.get("category", "")
        location = (request.form.get("location") or "").strip()
        if len(title) < 4 or len(title) > 120 or len(description) < 20 or category not in CATEGORIES or price <= 0 or len(location) < 2:
            flash("Check the title, description, category, price and location.", "error")
        else:
            try:
                image_filename = save_listing_image(request.files.get("image"))
            except ValueError as error:
                flash(str(error), "error")
            else:
                item = Listing(owner_id=current_user.id, title=title, description=description, category=category,
                              price=price, location=location, image_filename=image_filename,
                              status="active" if current_user.role == "admin" else "pending")
                db.session.add(item)
                db.session.commit()
                flash("Listing published." if item.status == "active" else "Listing submitted for admin review.", "success")
                return redirect(url_for("seller_dashboard"))
    return render_template("main.html", page="new_listing")


@app.route("/listing/<int:item_id>/edit", methods=["GET", "POST"])
@roles_required("seller", "admin")
def edit_listing(item_id):
    item = db.get_or_404(Listing, item_id)
    if item.owner_id != current_user.id and current_user.role != "admin":
        abort(403)
    if request.method == "POST":
        try:
            price = Decimal(request.form.get("price", "0"))
        except InvalidOperation:
            price = Decimal("0")
        title = (request.form.get("title") or "").strip()
        description = (request.form.get("description") or "").strip()
        category = request.form.get("category", "")
        location = (request.form.get("location") or "").strip()
        if len(title) < 4 or len(title) > 120 or len(description) < 20 or category not in CATEGORIES or price <= 0 or len(location) < 2:
            flash("Check the title, description, category, price and location.", "error")
        else:
            try:
                image_filename = save_listing_image(request.files.get("image"))
            except ValueError as error:
                flash(str(error), "error")
            else:
                if image_filename:
                    remove_listing_image(item.image_filename)
                    item.image_filename = image_filename
                item.title, item.description = title, description
                item.category, item.price, item.location = category, price, location
                item.status = "active" if current_user.role == "admin" else "pending"
                db.session.commit()
                flash("Listing updated." if current_user.role == "admin" else "Changes saved and sent for review.", "success")
                return redirect(url_for("seller_dashboard"))
    return render_template("main.html", page="edit_listing", item=item)


@app.post("/listing/<int:item_id>/delete")
@roles_required("seller", "admin")
def delete_listing(item_id):
    item = db.get_or_404(Listing, item_id)
    if item.owner_id != current_user.id and current_user.role != "admin":
        abort(403)
    remove_listing_image(item.image_filename)
    db.session.delete(item)
    db.session.commit()
    flash("Listing deleted.", "success")
    return redirect(url_for("seller_dashboard"))


@app.route("/seller")
@roles_required("seller", "admin")
def seller_dashboard():
    listings = Listing.query.filter_by(owner_id=current_user.id).order_by(Listing.created_at.desc()).all()
    enquiries = Message.query.filter_by(recipient_id=current_user.id).order_by(Message.created_at.desc()).limit(10).all()
    return render_template("main.html", page="seller", listings=listings, enquiries=enquiries)


@app.route("/listing/<int:item_id>")
def detail(item_id):
    item = db.get_or_404(Listing, item_id)
    if item.status != "active" and (not current_user.is_authenticated or (current_user.id != item.owner_id and current_user.role != "admin")):
        abort(404)
    return render_template("main.html", page="detail", item=item)


@app.post("/listing/<int:item_id>/enquire")
@login_required
def enquire(item_id):
    item = db.get_or_404(Listing, item_id)
    body = (request.form.get("body") or "").strip()
    if item.status != "active" or item.owner_id == current_user.id or len(body) < 10 or len(body) > 2000:
        flash("This enquiry could not be sent. Check your message and try again.", "error")
    else:
        db.session.add(Message(sender_id=current_user.id, recipient_id=item.owner_id, listing_id=item.id, body=body))
        db.session.commit()
        flash("Your enquiry has been sent.", "success")
    return redirect(url_for("detail", item_id=item.id))


@app.route("/inbox")
@login_required
def inbox():
    received = Message.query.filter_by(recipient_id=current_user.id).order_by(Message.created_at.desc()).all()
    sent = Message.query.filter_by(sender_id=current_user.id).order_by(Message.created_at.desc()).all()
    return render_template("main.html", page="inbox", received=received, sent=sent)


@app.post("/message/<int:message_id>/reply")
@login_required
def reply(message_id):
    original = db.get_or_404(Message, message_id)
    if current_user.id not in {original.sender_id, original.recipient_id}:
        abort(403)
    body = (request.form.get("body") or "").strip()
    if len(body) < 10 or len(body) > 2000:
        flash("Reply must be 10 to 2,000 characters.", "error")
    else:
        target = original.sender_id if current_user.id == original.recipient_id else original.recipient_id
        db.session.add(Message(sender_id=current_user.id, recipient_id=target, listing_id=original.listing_id, body=body))
        db.session.commit()
        flash("Reply sent.", "success")
    return redirect(url_for("inbox"))


@app.route("/admin")
@roles_required("admin")
def admin_dashboard():
    pending = Listing.query.filter_by(status="pending").order_by(Listing.created_at.asc()).all()
    return render_template("main.html", page="admin", pending=pending, member_count=User.query.count())


@app.post("/admin/listing/<int:item_id>/<decision>")
@roles_required("admin")
def moderate(item_id, decision):
    item = db.get_or_404(Listing, item_id)
    if decision not in {"approve", "reject"}:
        abort(404)
    item.status = "active" if decision == "approve" else "rejected"
    db.session.commit()
    flash("Listing " + decision + "d.", "success")
    return redirect(url_for("admin_dashboard"))


@app.get("/health")
def health():
    return {"status": "ok", "service": "Heroic Network"}


@app.errorhandler(403)
def forbidden(_error):
    return render_template("main.html", page="error", code=403, message="You do not have permission to access this page."), 403


@app.errorhandler(404)
def missing(_error):
    return render_template("main.html", page="error", code=404, message="That page could not be found."), 404


with app.app_context():
    db.create_all()


if __name__ == "__main__":
    app.run(debug=os.environ.get("FLASK_DEBUG", "false").lower() == "true")
