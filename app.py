import os
import random
from datetime import date, datetime
import requests
from flask import Flask, jsonify, request, render_template, redirect
from flask_sqlalchemy import SQLAlchemy
from flask_login import (
    LoginManager, UserMixin, login_user, logout_user,
    login_required, current_user
)
from werkzeug.security import generate_password_hash, check_password_hash
from itsdangerous import URLSafeTimedSerializer, BadSignature, SignatureExpired
from food_safety import analyze_food

app = Flask(__name__)
db_url = os.getenv("DATABASE_URL", "sqlite:///expirywise.db")
if db_url.startswith("postgres://"):
    db_url = db_url.replace("postgres://", "postgresql://", 1)
app.config.update(
    SECRET_KEY=os.getenv("SECRET_KEY", "expirywise-secret-key-2026"),
    SQLALCHEMY_DATABASE_URI=db_url,
    SQLALCHEMY_TRACK_MODIFICATIONS=False,
)
db = SQLAlchemy(app)
login_manager = LoginManager(app)
otp_serializer = URLSafeTimedSerializer(app.config["SECRET_KEY"])


class User(UserMixin, db.Model):
    id = db.Column(db.Integer, primary_key=True)
    full_name = db.Column(db.String(120), default="")
    email = db.Column(db.String(255), unique=True, nullable=True, index=True)
    phone = db.Column(db.String(30), unique=True, nullable=True, index=True)
    twitter_handle = db.Column(db.String(80), unique=True, nullable=True, index=True)
    password_hash = db.Column(db.String(255), default="")
    allergies = db.Column(db.String(500), default="")
    created_at = db.Column(db.DateTime, default=datetime.utcnow)


class FoodItem(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("user.id"), nullable=False, index=True)
    product_name = db.Column(db.String(200), nullable=False)
    category = db.Column(db.String(50), default="pantry")
    quantity = db.Column(db.Float, default=1)
    unit = db.Column(db.String(20), default="pcs")
    purchase_date = db.Column(db.Date)
    expiry_date = db.Column(db.Date, nullable=False, index=True)
    storage_location = db.Column(db.String(20), default="Pantry")
    barcode = db.Column(db.String(50))
    ingredients = db.Column(db.Text, default="")
    notes = db.Column(db.Text, default="")
    created_at = db.Column(db.DateTime, default=datetime.utcnow)


@login_manager.user_loader
def load_user(uid):
    return db.session.get(User, int(uid))


@login_manager.unauthorized_handler
def unauthorized():
    if request.path.startswith("/api/"):
        return jsonify(error="Login required"), 401
    return redirect("/")


def parse_date(s):
    try:
        return datetime.strptime(s, "%Y-%m-%d").date()
    except (TypeError, ValueError):
        return None


def days_left(expiry, today=None):
    return (expiry - (today or date.today())).days


def status_of(d):
    if d < 0:
        return "expired"
    if d == 0:
        return "expires_today"
    if d <= 7:
        return "expiring_soon"
    return "fresh"


def item_json(i):
    d = days_left(i.expiry_date)
    return dict(
        id=i.id,
        product_name=i.product_name,
        category=i.category,
        quantity=i.quantity,
        unit=i.unit,
        storage_location=i.storage_location,
        purchase_date=str(i.purchase_date or ""),
        expiry_date=str(i.expiry_date),
        barcode=i.barcode,
        days_left=d,
        status=status_of(d),
    )


PAGES = {
    "/": "login.html",
    "/login-welcome/LoginWelcome.html": "login.html",
    "/home-dashboard/HomeDashboard.html": "dashboard.html",
    "/add-food-item/AddFoodItem.html": "add_food.html",
    "/food-inventory/FoodInventory.html": "inventory.html",
    "/profile-settings/ProfileSettings.html": "profile.html",
    "/barcode-scanner/BarcodeScanner.html": "scanner.html",
}
for path, tpl in PAGES.items():
    app.add_url_rule(path, endpoint=path, view_func=(lambda t=tpl: render_template(t)))


# ---------- Auth: Email, Google, Twitter/X, Phone OTP & Password ----------
@app.post("/api/register")
def register():
    d = request.get_json(force=True)
    email = (d.get("email") or "").strip().lower()
    pw = d.get("password") or ""
    if "@" not in email or len(pw) < 8:
        return jsonify(error="Valid email and password of 8+ characters required"), 400
    if User.query.filter_by(email=email).first():
        return jsonify(error="Email already registered"), 409
    u = User(email=email, full_name=d.get("full_name", ""), password_hash=generate_password_hash(pw))
    db.session.add(u)
    db.session.commit()
    login_user(u)
    return jsonify(ok=True)


@app.post("/api/login")
def login():
    d = request.get_json(force=True)
    u = User.query.filter_by(email=(d.get("email") or "").strip().lower()).first()
    if not u or not u.password_hash or not check_password_hash(u.password_hash, d.get("password") or ""):
        return jsonify(error="Invalid email or password"), 401
    login_user(u)
    return jsonify(ok=True)


@app.post("/api/social-login")
def social_login():
    d = request.get_json(force=True)
    provider = (d.get("provider") or "google").strip().lower()  # google | twitter | email
    identifier = (d.get("identifier") or "").strip()

    if provider in ("google", "email"):
        email = (identifier or f"demo.{provider}@gmail.com").lower()
        if "@" not in email:
            return jsonify(error="Please enter a valid email address."), 400
        u = User.query.filter_by(email=email).first()
        if not u:
            u = User(email=email, full_name=email.split("@")[0].replace(".", " ").title())
            db.session.add(u)
            db.session.commit()
    elif provider == "twitter":
        handle = "@" + (identifier or "expirywise_user").lstrip("@").lower()
        u = User.query.filter_by(twitter_handle=handle).first()
        if not u:
            u = User(twitter_handle=handle, full_name=handle)
            db.session.add(u)
            db.session.commit()
    else:
        return jsonify(error="Unsupported login provider"), 400

    login_user(u)
    return jsonify(ok=True)


@app.post("/api/otp/send")
def send_otp():
    d = request.get_json(force=True)
    channel = (d.get("channel") or "phone").strip().lower()
    identifier = (d.get("identifier") or "").strip()
    dial_code = (d.get("dial_code") or "+91").strip()

    if channel == "phone":
        digits = "".join(ch for ch in identifier if ch.isdigit())
        if len(digits) < 6 or len(digits) > 15:
            return jsonify(error="Enter a valid phone number (6 to 15 digits)."), 400
        identifier = f"{dial_code}{digits}"
    elif channel == "email":
        identifier = identifier.lower()
        if "@" not in identifier or "." not in identifier.split("@")[-1]:
            return jsonify(error="Enter a valid email address."), 400
    elif channel == "twitter":
        identifier = "@" + identifier.lstrip("@").lower()
        if len(identifier) < 3:
            return jsonify(error="Enter a valid X / Twitter handle (e.g., @sakthi)."), 400
    else:
        return jsonify(error="Unsupported OTP channel."), 400

    otp_code = f"{random.randint(100000, 999999)}"
    token = otp_serializer.dumps({"channel": channel, "identifier": identifier, "code": otp_code})
    print(f"\n[EXPIRYWISE OTP] Channel: {channel.upper()} | To: {identifier} | OTP: {otp_code}\n", flush=True)
    return jsonify(
        ok=True,
        message=f"6-digit OTP generated for {identifier}.",
        demo_otp=otp_code,
        otp_token=token,
    )


@app.post("/api/otp/verify")
def verify_otp():
    d = request.get_json(force=True)
    entered = (d.get("otp") or "").strip()
    token = d.get("otp_token") or ""
    if not token:
        return jsonify(error="Please click 'Get OTP' first."), 400
    try:
        pending = otp_serializer.loads(token, max_age=300)
    except SignatureExpired:
        return jsonify(error="OTP expired. Please request a new OTP."), 400
    except BadSignature:
        return jsonify(error="Invalid OTP session. Please request a new OTP."), 400

    if entered != pending["code"]:
        return jsonify(error="Incorrect OTP. Please enter the exact 6-digit code."), 401

    channel = pending["channel"]
    identifier = pending["identifier"]

    if channel == "phone":
        u = User.query.filter_by(phone=identifier).first()
        if not u:
            u = User(phone=identifier, full_name=f"User {identifier[-4:]}")
            db.session.add(u)
            db.session.commit()
    elif channel == "email":
        u = User.query.filter_by(email=identifier).first()
        if not u:
            u = User(email=identifier, full_name=identifier.split("@")[0])
            db.session.add(u)
            db.session.commit()
    else:
        u = User.query.filter_by(twitter_handle=identifier).first()
        if not u:
            u = User(twitter_handle=identifier, full_name=identifier)
            db.session.add(u)
            db.session.commit()

    login_user(u)
    return jsonify(ok=True)


@app.post("/api/logout")
@login_required
def logout():
    logout_user()
    return jsonify(ok=True)


@app.get("/api/me")
@login_required
def me():
    contact = current_user.email or current_user.phone or current_user.twitter_handle or "Member"
    return jsonify(
        contact=contact,
        full_name=current_user.full_name or contact,
        allergies=[a for a in current_user.allergies.split(",") if a],
    )


@app.route("/api/allergies", methods=["GET", "PUT"])
@login_required
def allergies():
    if request.method == "PUT":
        current_user.allergies = ",".join((request.get_json(force=True).get("allergies") or []))[:500]
        db.session.commit()
    return jsonify(allergies=[a for a in current_user.allergies.split(",") if a])


# ---------- Food CRUD ----------
@app.route("/api/food", methods=["GET", "POST"])
@login_required
def food():
    if request.method == "POST":
        d = request.get_json(force=True)
        exp = parse_date(d.get("expiry_date"))
        if not d.get("product_name") or not exp:
            return jsonify(error="Product name and valid expiry date (YYYY-MM-DD) required"), 400
        i = FoodItem(
            user_id=current_user.id,
            product_name=d["product_name"].strip(),
            category=d.get("category", "pantry").lower(),
            quantity=d.get("quantity") or 1,
            unit=d.get("unit", "pcs"),
            purchase_date=parse_date(d.get("purchase_date")),
            expiry_date=exp,
            storage_location=d.get("storage_location", "Pantry"),
            barcode=d.get("barcode"),
            ingredients=d.get("ingredients", ""),
            notes=d.get("notes", ""),
        )
        db.session.add(i)
        db.session.commit()
        return jsonify(item_json(i)), 201

    q = FoodItem.query.filter_by(user_id=current_user.id)
    if request.args.get("q"):
        q = q.filter(FoodItem.product_name.ilike(f"%{request.args['q']}%"))
    if request.args.get("category"):
        q = q.filter_by(category=request.args["category"].lower())
    items = [item_json(i) for i in q.order_by(FoodItem.expiry_date).all()]
    if request.args.get("status"):
        items = [i for i in items if i["status"] == request.args["status"]]
    return jsonify(items)


@app.route("/api/food/<int:item_id>", methods=["PUT", "DELETE"])
@login_required
def food_one(item_id):
    i = FoodItem.query.filter_by(id=item_id, user_id=current_user.id).first_or_404()
    if request.method == "DELETE":
        db.session.delete(i)
        db.session.commit()
        return jsonify(ok=True)
    d = request.get_json(force=True)
    for f in ("product_name", "category", "quantity", "unit", "storage_location", "notes"):
        if f in d:
            setattr(i, f, d[f])
    if "expiry_date" in d:
        exp = parse_date(d["expiry_date"])
        if not exp:
            return jsonify(error="Invalid expiry date"), 400
        i.expiry_date = exp
    db.session.commit()
    return jsonify(item_json(i))


@app.get("/api/dashboard")
@login_required
def dashboard():
    items = [item_json(i) for i in FoodItem.query.filter_by(user_id=current_user.id).all()]
    c = lambda s: sum(1 for i in items if i["status"] == s)
    return jsonify(
        total=len(items),
        fresh=c("fresh"),
        expiring_soon=c("expiring_soon"),
        expires_today=c("expires_today"),
        expired=c("expired"),
        upcoming=sorted([i for i in items if i["days_left"] <= 7], key=lambda x: x["days_left"])[:10],
    )


OFF_CATEGORY_MAP = {
    "dairies": "dairy", "milks": "dairy", "cheeses": "dairy", "yogurts": "dairy",
    "fruits": "produce", "vegetables": "produce", "meats": "meat", "poultry": "meat",
    "fishes": "seafood", "seafood": "seafood", "breads": "bakery", "biscuits": "bakery",
    "snacks": "snacks", "beverages": "beverage", "juices": "beverage",
}


@app.get("/api/scan/barcode/<code>")
@login_required
def barcode_lookup(code):
    if not code.isdigit() or not 8 <= len(code) <= 14:
        return jsonify(found=False, error="Invalid barcode"), 400
    try:
        r = requests.get(
            f"https://world.openfoodfacts.org/api/v2/product/{code}.json",
            params={"fields": "product_name,brands,categories_tags,ingredients_text,allergens_tags"},
            headers={"User-Agent": "ExpiryWise/1.0"},
            timeout=8,
        )
        data = r.json()
    except Exception as e:
        return jsonify(found=False, error=f"Product database unreachable: {e}"), 502
    if data.get("status") != 1:
        return jsonify(found=False, error="Product not found. Please enter details manually."), 404
    p = data["product"]
    cat = "pantry"
    for tag in p.get("categories_tags", []):
        word = tag.split(":")[-1]
        for k, v in OFF_CATEGORY_MAP.items():
            if k in word:
                cat = v
                break
        if cat != "pantry":
            break
    return jsonify(
        found=True,
        barcode=code,
        product_name=p.get("product_name", ""),
        brand=p.get("brands", ""),
        category=cat,
        ingredients=p.get("ingredients_text", ""),
        allergen_tags=p.get("allergens_tags", []),
    )


@app.post("/api/analyze")
@login_required
def analyze():
    d = request.get_json(force=True)
    exp = parse_date(d.get("expiry_date"))
    days = days_left(exp, parse_date(d.get("today"))) if exp else None
    mine = [a for a in current_user.allergies.split(",") if a]
    return jsonify(
        analyze_food(
            d.get("category"),
            days,
            d.get("ingredients", ""),
            d.get("allergen_tags", []),
            mine,
            d.get("storage_location", ""),
        )
    )


with app.app_context():
    db.create_all()
@app.get("/manifest.json")
def manifest():
    return jsonify({
        "name": "EXPIRYWISE — Food Expiry & Safety",
        "short_name": "EXPIRYWISE",
        "description": "Smart food expiry scanner, disease awareness, allergen checker, and storage guide.",
        "start_url": "/",
        "display": "standalone",
        "background_color": "#F8FAF5",
        "theme_color": "#006837",
        "icons": [
            {
                "src": "https://cdn-icons-png.flaticon.com/512/3081/3081840.png",
                "sizes": "512x512",
                "type": "image/png",
                "purpose": "any maskable"
            }
        ]
    })


@app.get("/sw.js")
def service_worker():
    return app.response_class(
        "self.addEventListener('fetch', function(e) {});",
        mimetype="application/javascript"
    )

if __name__ == "__main__":
    app.run(debug=True, port=5000)
