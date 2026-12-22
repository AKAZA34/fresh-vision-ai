"""FreshVision AI - Main Flask Application.

Intelligent Food Freshness Detection and Quality Inspection System.
Features:
- Real pretrained AI produce validation & food identification (CLIP via Transformers)
- Image integrity, blur, and exposure validation (Pillow + OpenCV)
- Live Camera Detection sharing the exact same backend validation & AI pipeline
- Fresh / Moderate / Visibly Spoiled classification with calibrated probabilities
- Food-specific observations, storage guidance, preservation tips, & shelf-life estimates
- Searchable/filterable history, CSV export, and downloadable HTML/JSON scan reports
- Secure authentication, CSRF protection, private image serving, and Admin dashboard
"""

import csv
import io
import json
import math
import re
import secrets
import uuid
from functools import wraps
from pathlib import Path
from typing import Dict, Optional, Tuple
from urllib.parse import urlparse

from flask import (
    Flask,
    Response,
    abort,
    flash,
    g,
    jsonify,
    redirect,
    render_template,
    request,
    send_from_directory,
    session,
    url_for,
)
from werkzeug.middleware.proxy_fix import ProxyFix
from werkzeug.security import check_password_hash, generate_password_hash
from werkzeug.utils import secure_filename

from classifier import (
    AI_DISCLAIMER,
    ImageValidationError,
    ModelUnavailableError,
    classify_produce_image,
    get_model_status,
    validate_image_file,
)
from config import Config
from database import close_db, get_db, init_db, utc_now_iso
from recommendations import PRODUCE_OPTIONS, get_storage_recommendations

EMAIL_REGEX = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")
VALID_CLASSES = ("Fresh", "Moderate", "Visibly Spoiled")
VALID_SOURCES = ("upload", "camera")
MIME_TO_EXT = {
    "image/jpeg": ".jpg",
    "image/jpg": ".jpg",
    "image/png": ".png",
    "image/webp": ".webp",
}


def is_safe_redirect(target: Optional[str]) -> bool:
    """Ensure a redirect target stays on the same origin."""
    if not target:
        return False
    parsed = urlparse(target)
    return not parsed.scheme and not parsed.netloc and target.startswith("/")


def allowed_extension(filename: str, allowed_set: set) -> bool:
    """Check if the filename has an allowed image extension."""
    ext = Path(filename).suffix.lower()
    return ext in allowed_set


def _is_api_request() -> bool:
    return request.path.startswith("/api/")


def _csv_safe(value: object) -> str:
    """Neutralize spreadsheet formula injection when exporting CSV cells."""
    text = str(value if value is not None else "")
    if text and text[0] in ("=", "+", "-", "@", "\t", "\r"):
        return "'" + text
    return text


def _safe_json_loads(raw: Optional[str], fallback):
    if not raw:
        return fallback
    try:
        return json.loads(raw)
    except (ValueError, TypeError):
        return fallback


def create_app() -> Flask:
    """Application factory creating and configuring the Flask app."""
    app = Flask(__name__)
    app.config.from_object(Config)

    # Trust one reverse-proxy hop (e.g. Render HTTPS termination) for scheme/host.
    app.wsgi_app = ProxyFix(app.wsgi_app, x_proto=1, x_host=1)

    # Ensure required runtime directories exist.
    Path(app.config["INSTANCE_DIR"]).mkdir(parents=True, exist_ok=True)
    Path(app.config["DATABASE_PATH"]).parent.mkdir(parents=True, exist_ok=True)
    Path(app.config["UPLOAD_FOLDER"]).mkdir(parents=True, exist_ok=True)

    # Initialize/migrate SQLite schema and default admin account.
    init_db(app)

    # Close SQLite connection cleanly at end of each request.
    app.teardown_appcontext(close_db)

    # ------------------------------------------------------------------
    # Security Headers & Request Context Helpers
    # ------------------------------------------------------------------

    @app.after_request
    def apply_security_headers(response: Response) -> Response:
        response.headers.setdefault("X-Content-Type-Options", "nosniff")
        response.headers.setdefault("X-Frame-Options", "SAMEORIGIN")
        response.headers.setdefault("Referrer-Policy", "strict-origin-when-cross-origin")
        # Allow camera access on this origin only for Live Camera Detection.
        response.headers.setdefault("Permissions-Policy", "camera=(self), microphone=()")
        return response

    def get_csrf_token() -> str:
        """Return the current session's CSRF token, creating one if absent."""
        if "csrf_token" not in session:
            session["csrf_token"] = secrets.token_hex(32)
        return session["csrf_token"]

    @app.before_request
    def load_logged_in_user() -> None:
        """Load the current authenticated user into flask.g for every request."""
        user_id = session.get("user_id")
        if user_id is None:
            g.user = None
            return

        db = get_db(app)
        user = db.execute(
            "SELECT id, full_name, email, role, is_active, created_at FROM users WHERE id = ?",
            (user_id,),
        ).fetchone()

        if user is None or user["is_active"] == 0:
            session.clear()
            g.user = None
        else:
            g.user = user

    @app.before_request
    def verify_csrf_token() -> None:
        """Validate the CSRF token on all state-changing POST requests."""
        if request.method == "POST":
            session_token = session.get("csrf_token")
            submitted_token = request.form.get("csrf_token") or request.headers.get(
                "X-CSRF-Token"
            )
            if not session_token or not submitted_token or not secrets.compare_digest(
                session_token, submitted_token
            ):
                msg = "Security validation failed or your session expired. Please refresh the page and try again."
                if _is_api_request():
                    return jsonify({"ok": False, "code": "csrf_error", "error": msg}), 400
                flash(msg, "error")
                abort(400)

    @app.context_processor
    def inject_template_globals():
        """Make common values available to all Jinja2 templates."""
        return {
            "csrf_token": get_csrf_token(),
            "current_user": g.get("user"),
            "ai_model_name": app.config["CLIP_MODEL_NAME"],
            "ai_disclaimer": AI_DISCLAIMER,
            "model_status": get_model_status(app.config["CLIP_MODEL_NAME"]),
        }

    # ------------------------------------------------------------------
    # Authentication Decorators
    # ------------------------------------------------------------------

    def login_required(view):
        @wraps(view)
        def wrapped_view(**kwargs):
            if g.user is None:
                if _is_api_request():
                    return (
                        jsonify(
                            {
                                "ok": False,
                                "code": "unauthorized",
                                "error": "Please sign in to analyze images.",
                            }
                        ),
                        401,
                    )
                flash("Please sign in to access this page.", "info")
                return redirect(url_for("login", next=request.path))
            return view(**kwargs)

        return wrapped_view

    def admin_required(view):
        @wraps(view)
        def wrapped_view(**kwargs):
            if g.user is None:
                flash("Please sign in with an admin account to view the admin dashboard.", "info")
                return redirect(url_for("login", next=request.path))
            if g.user["role"] != "admin":
                flash("Access denied. Administrator privileges are required.", "error")
                return redirect(url_for("dashboard"))
            return view(**kwargs)

        return wrapped_view

    # ------------------------------------------------------------------
    # Shared Image Validation, AI Analysis & Persistence Pipeline
    # ------------------------------------------------------------------

    def process_and_save_scan(
        file_storage,
        produce_hint: str = "Auto-detect (AI)",
        custom_produce: str = "",
        source_type: str = "upload",
    ) -> Tuple[int, Dict[str, object]]:
        """Validate, classify via CLIP + OpenCV, save to SQLite, and return (scan_id, payload).

        Raises ImageValidationError for invalid/non-produce/blurry/uncertain images
        and ModelUnavailableError if the AI model cannot run.
        Never saves rejected images to SQLite or leaves temp files on disk.
        """
        if source_type not in VALID_SOURCES:
            source_type = "upload"

        if not file_storage or not file_storage.filename or file_storage.filename.strip() == "":
            raise ImageValidationError(
                "No image selected. Please choose or capture a JPG, PNG, or WEBP photo.",
                code="empty_upload",
            )

        raw_name = secure_filename(file_storage.filename)
        if not raw_name:
            raw_name = "camera_capture.jpg" if source_type == "camera" else "uploaded_image.jpg"

        ext = Path(raw_name).suffix.lower()
        if not ext and file_storage.mimetype:
            ext = MIME_TO_EXT.get(file_storage.mimetype.lower(), "")
            raw_name = raw_name + ext

        if ext not in app.config["ALLOWED_EXTENSIONS"]:
            raise ImageValidationError(
                "Unsupported file format. Only JPG, JPEG, PNG, and WEBP images are allowed.",
                code="unsupported_format",
            )

        # Clean optional user hint.
        if produce_hint == "__other__" and custom_produce.strip():
            effective_hint = custom_produce.strip()[:60]
        elif produce_hint in PRODUCE_OPTIONS:
            effective_hint = produce_hint
        else:
            effective_hint = "Auto-detect (AI)"

        stored_filename = f"{uuid.uuid4().hex}{ext}"
        upload_dir = Path(app.config["UPLOAD_FOLDER"])
        upload_dir.mkdir(parents=True, exist_ok=True)
        saved_path = upload_dir / stored_filename

        try:
            file_storage.save(str(saved_path))
            file_size = saved_path.stat().st_size

            if file_size == 0:
                raise ImageValidationError(
                    "The uploaded file is empty. Please upload a valid image.",
                    code="empty_file",
                )

            # Stage 0: Integrity, format, dimensions, blur, and exposure validation.
            width, height, _fmt, quality_metrics = validate_image_file(
                saved_path,
                allowed_formats=app.config["ALLOWED_IMAGE_FORMATS"],
                min_dim=app.config["MIN_IMAGE_DIMENSION"],
                max_dim=app.config["MAX_IMAGE_DIMENSION"],
                blur_threshold=app.config["BLUR_LAPLACIAN_THRESHOLD"],
                min_brightness=app.config["MIN_BRIGHTNESS_MEAN"],
                max_brightness=app.config["MAX_BRIGHTNESS_MEAN"],
                min_contrast=app.config["MIN_CONTRAST_STD"],
            )

            # Stage 1 & 2: Real CLIP produce gate + food identification + freshness analysis.
            prediction = classify_produce_image(
                image_path=saved_path,
                quality_metrics=quality_metrics,
                model_name=app.config["CLIP_MODEL_NAME"],
                user_hint=effective_hint,
                min_produce_prob=app.config["MIN_PRODUCE_PROBABILITY"],
                certain_produce_prob=app.config["CERTAIN_PRODUCE_PROBABILITY"],
                min_food_id_conf=app.config["MIN_FOOD_ID_CONFIDENCE"],
                min_freshness_conf=app.config["MIN_FRESHNESS_CONFIDENCE"],
            )

            detected_food = str(prediction["detected_food"])
            classification = str(prediction["classification"])

            # Storage, preservation, and estimated shelf life tailored to AI-detected food.
            rec = get_storage_recommendations(
                classification=classification,
                produce_name=detected_food,
                is_demo=False,
            )

            created_at = utc_now_iso()
            db = get_db(app)
            cursor = db.execute(
                """
                INSERT INTO scans (
                    user_id, produce_name, detected_food, food_confidence, food_category,
                    source_type, original_filename, stored_filename,
                    image_width, image_height, file_size_bytes,
                    classification, demo_confidence, is_demo, model_version,
                    analysis_summary, metrics_json, class_probs_json, observations_json,
                    recommendation, storage_tips_json, preservation_tips_json,
                    shelf_life_estimate, quality_status, created_at
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    g.user["id"],
                    detected_food,
                    detected_food,
                    prediction["food_confidence"],
                    prediction["food_category"],
                    source_type,
                    raw_name[:120],
                    stored_filename,
                    width,
                    height,
                    file_size,
                    classification,
                    prediction["confidence"],
                    0,  # Real AI prediction (not demo)
                    prediction["model_version"],
                    prediction["analysis_summary"],
                    json.dumps(prediction["metrics"]),
                    json.dumps(prediction["class_probs"]),
                    json.dumps(prediction["observations"]),
                    rec["summary"],
                    json.dumps(rec["tips"]),
                    json.dumps(rec["preservation_tips"]),
                    rec["shelf_life_estimate"],
                    prediction["quality_status"],
                    created_at,
                ),
            )
            db.commit()
            scan_id = int(cursor.lastrowid)

            payload = {
                "scan_id": scan_id,
                "result_url": url_for("result", scan_id=scan_id),
                "report_url": url_for("download_report", scan_id=scan_id, format="html"),
                "image_url": url_for("serve_upload", filename=stored_filename),
                "detected_food": detected_food,
                "food_category": prediction["food_category"],
                "food_confidence": prediction["food_confidence"],
                "top_food_candidates": prediction["top_food_candidates"],
                "classification": classification,
                "confidence": prediction["confidence"],
                "quality_status": prediction["quality_status"],
                "low_freshness_certainty": prediction["low_freshness_certainty"],
                "class_probs": prediction["class_probs"],
                "analysis_summary": prediction["analysis_summary"],
                "observations": prediction["observations"],
                "metrics": prediction["metrics"],
                "recommendation": rec["summary"],
                "storage_tips": rec["tips"],
                "preservation_tips": rec["preservation_tips"],
                "shelf_life_estimate": rec["shelf_life_estimate"],
                "source_type": source_type,
                "model_version": prediction["model_version"],
                "created_at": created_at,
                "disclaimer": AI_DISCLAIMER,
            }
            return scan_id, payload
        except (ImageValidationError, ModelUnavailableError):
            if saved_path.exists():
                saved_path.unlink(missing_ok=True)
            raise
        except Exception:
            if saved_path.exists():
                saved_path.unlink(missing_ok=True)
            raise

    # ------------------------------------------------------------------
    # Utility Query Helpers
    # ------------------------------------------------------------------

    def get_scan_stats(user_id: Optional[int] = None) -> dict:
        """Compute scan statistics, source counts, and top detected foods."""
        db = get_db(app)
        if user_id is not None:
            rows = db.execute(
                """
                SELECT classification, COUNT(*) AS count, AVG(demo_confidence) AS avg_conf
                FROM scans
                WHERE user_id = ?
                GROUP BY classification
                """,
                (user_id,),
            ).fetchall()
            meta = db.execute(
                """
                SELECT
                    SUM(CASE WHEN source_type = 'camera' THEN 1 ELSE 0 END) AS camera_scans,
                    SUM(CASE WHEN source_type != 'camera' OR source_type IS NULL THEN 1 ELSE 0 END) AS upload_scans,
                    SUM(CASE WHEN is_demo = 0 THEN 1 ELSE 0 END) AS ai_scans,
                    SUM(CASE WHEN is_demo = 1 THEN 1 ELSE 0 END) AS legacy_demo_scans
                FROM scans
                WHERE user_id = ?
                """,
                (user_id,),
            ).fetchone()
            top_foods = db.execute(
                """
                SELECT COALESCE(NULLIF(detected_food, ''), produce_name) AS food, COUNT(*) AS cnt
                FROM scans
                WHERE user_id = ?
                GROUP BY food
                ORDER BY cnt DESC, food ASC
                LIMIT 5
                """,
                (user_id,),
            ).fetchall()
        else:
            rows = db.execute(
                """
                SELECT classification, COUNT(*) AS count, AVG(demo_confidence) AS avg_conf
                FROM scans
                GROUP BY classification
                """
            ).fetchall()
            meta = db.execute(
                """
                SELECT
                    SUM(CASE WHEN source_type = 'camera' THEN 1 ELSE 0 END) AS camera_scans,
                    SUM(CASE WHEN source_type != 'camera' OR source_type IS NULL THEN 1 ELSE 0 END) AS upload_scans,
                    SUM(CASE WHEN is_demo = 0 THEN 1 ELSE 0 END) AS ai_scans,
                    SUM(CASE WHEN is_demo = 1 THEN 1 ELSE 0 END) AS legacy_demo_scans
                FROM scans
                """
            ).fetchone()
            top_foods = db.execute(
                """
                SELECT COALESCE(NULLIF(detected_food, ''), produce_name) AS food, COUNT(*) AS cnt
                FROM scans
                GROUP BY food
                ORDER BY cnt DESC, food ASC
                LIMIT 5
                """
            ).fetchall()

        counts = {label: 0 for label in VALID_CLASSES}
        weighted_conf = 0.0
        total = 0

        for row in rows:
            label = row["classification"]
            cnt = int(row["count"])
            if label in counts:
                counts[label] = cnt
            total += cnt
            weighted_conf += (row["avg_conf"] or 0.0) * cnt

        def pct(value: int) -> float:
            return round((value / total) * 100.0, 1) if total > 0 else 0.0

        return {
            "total": total,
            "fresh": counts["Fresh"],
            "moderate": counts["Moderate"],
            "spoiled": counts["Visibly Spoiled"],
            "fresh_pct": pct(counts["Fresh"]),
            "moderate_pct": pct(counts["Moderate"]),
            "spoiled_pct": pct(counts["Visibly Spoiled"]),
            "avg_confidence": round(weighted_conf / total, 1) if total > 0 else 0.0,
            "camera_scans": int((meta["camera_scans"] if meta else 0) or 0),
            "upload_scans": int((meta["upload_scans"] if meta else 0) or 0),
            "ai_scans": int((meta["ai_scans"] if meta else 0) or 0),
            "legacy_demo_scans": int((meta["legacy_demo_scans"] if meta else 0) or 0),
            "top_foods": [{"food": r["food"], "count": int(r["cnt"])} for r in top_foods],
        }

    # ------------------------------------------------------------------
    # Public & Health Routes
    # ------------------------------------------------------------------

    @app.route("/")
    def index():
        """Landing page introducing FreshVision AI."""
        return render_template("index.html")

    @app.route("/health")
    def health():
        """Health check endpoint exposing AI engine status."""
        status = get_model_status(app.config["CLIP_MODEL_NAME"])
        return jsonify(
            {
                "status": "ok",
                "app": "FreshVision AI",
                "ai_engine": status,
            }
        )

    @app.route("/api/model-status")
    def api_model_status():
        return jsonify({"ok": True, **get_model_status(app.config["CLIP_MODEL_NAME"])})

    # ------------------------------------------------------------------
    # Authentication Routes
    # ------------------------------------------------------------------

    @app.route("/register", methods=["GET", "POST"])
    def register():
        """Register a new standard user account."""
        if g.user is not None:
            return redirect(url_for("dashboard"))

        form_data = {"full_name": "", "email": ""}

        if request.method == "POST":
            full_name = request.form.get("full_name", "").strip()
            email = request.form.get("email", "").strip().lower()
            password = request.form.get("password", "")
            confirm_password = request.form.get("confirm_password", "")

            form_data = {"full_name": full_name, "email": email}
            errors = []

            if len(full_name) < 2 or len(full_name) > 80:
                errors.append("Full name must be between 2 and 80 characters.")
            if not EMAIL_REGEX.match(email):
                errors.append("Please enter a valid email address.")
            if len(password) < 8:
                errors.append("Password must be at least 8 characters long.")
            if password != confirm_password:
                errors.append("Passwords do not match.")

            db = get_db(app)
            if not errors:
                existing = db.execute(
                    "SELECT id FROM users WHERE email = ?", (email,)
                ).fetchone()
                if existing is not None:
                    errors.append("An account with this email already exists. Please log in instead.")

            if errors:
                for msg in errors:
                    flash(msg, "error")
                return render_template("register.html", form_data=form_data), 400

            db.execute(
                """
                INSERT INTO users (full_name, email, password_hash, role, is_active, created_at)
                VALUES (?, ?, ?, 'user', 1, ?)
                """,
                (full_name, email, generate_password_hash(password), utc_now_iso()),
            )
            db.commit()

            flash("Account created successfully! Please sign in to start scanning.", "success")
            return redirect(url_for("login"))

        return render_template("register.html", form_data=form_data)

    @app.route("/login", methods=["GET", "POST"])
    def login():
        """Authenticate an existing user."""
        if g.user is not None:
            return redirect(url_for("dashboard"))

        next_url = request.args.get("next") or request.form.get("next") or ""
        email_value = ""

        if request.method == "POST":
            email = request.form.get("email", "").strip().lower()
            password = request.form.get("password", "")
            email_value = email

            if not email or not password:
                flash("Please enter both your email and password.", "error")
                return render_template("login.html", email=email_value, next_url=next_url), 400

            db = get_db(app)
            user = db.execute(
                "SELECT id, full_name, email, password_hash, role, is_active FROM users WHERE email = ?",
                (email,),
            ).fetchone()

            if user is None or not check_password_hash(user["password_hash"], password):
                flash("Invalid email or password.", "error")
                return render_template("login.html", email=email_value, next_url=next_url), 401

            if user["is_active"] == 0:
                flash("This account has been deactivated. Please contact an administrator.", "error")
                return render_template("login.html", email=email_value, next_url=next_url), 403

            session.clear()
            session["user_id"] = user["id"]
            session["csrf_token"] = secrets.token_hex(32)

            flash(f"Welcome back, {user['full_name']}!", "success")
            if is_safe_redirect(next_url):
                return redirect(next_url)
            if user["role"] == "admin":
                return redirect(url_for("admin_dashboard"))
            return redirect(url_for("dashboard"))

        return render_template("login.html", email=email_value, next_url=next_url)

    @app.route("/logout", methods=["POST"])
    def logout():
        """Log out the current user safely via POST."""
        session.clear()
        flash("You have been signed out.", "info")
        return redirect(url_for("index"))

    # ------------------------------------------------------------------
    # Dashboard, Image Upload, Live Camera & JSON API Routes
    # ------------------------------------------------------------------

    @app.route("/dashboard")
    @login_required
    def dashboard():
        """Show the signed-in user's scan statistics and recent scans."""
        db = get_db(app)
        stats = get_scan_stats(user_id=g.user["id"])
        recent_scans = db.execute(
            """
            SELECT id, produce_name, detected_food, food_confidence, source_type,
                   original_filename, stored_filename, classification, demo_confidence,
                   is_demo, created_at
            FROM scans
            WHERE user_id = ?
            ORDER BY created_at DESC, id DESC
            LIMIT 6
            """,
            (g.user["id"],),
        ).fetchall()

        return render_template("dashboard.html", stats=stats, recent_scans=recent_scans)

    @app.route("/upload", methods=["GET", "POST"])
    @login_required
    def upload():
        """Upload a fruit or vegetable image for real AI validation & freshness analysis."""
        if request.method == "POST":
            produce_hint = request.form.get("produce_name", "Auto-detect (AI)").strip()
            custom_produce = request.form.get("custom_produce", "").strip()
            file = request.files.get("image")

            try:
                scan_id, payload = process_and_save_scan(
                    file_storage=file,
                    produce_hint=produce_hint,
                    custom_produce=custom_produce,
                    source_type="upload",
                )
            except ImageValidationError as exc:
                status_code = 422 if exc.code in ("not_produce", "uncertain_food", "blurry_image") else 400
                flash(exc.message, "error")
                return render_template("upload.html", produce_options=PRODUCE_OPTIONS), status_code
            except ModelUnavailableError as exc:
                flash(str(exc), "error")
                return render_template("upload.html", produce_options=PRODUCE_OPTIONS), 503
            except Exception:
                app.logger.exception("Unexpected error processing uploaded image")
                flash("An unexpected error occurred while analyzing the image. Please try again.", "error")
                return render_template("upload.html", produce_options=PRODUCE_OPTIONS), 500

            flash(
                f"Detected {payload['detected_food']} — assessed as {payload['classification']} "
                f"({payload['confidence']:.1f}% AI confidence).",
                "success",
            )
            return redirect(url_for("result", scan_id=scan_id))

        return render_template("upload.html", produce_options=PRODUCE_OPTIONS)

    @app.route("/camera")
    @login_required
    def camera():
        """Live Camera Detection page using browser getUserMedia API."""
        return render_template("camera.html", produce_options=PRODUCE_OPTIONS)

    @app.route("/api/analyze", methods=["POST"])
    @login_required
    def api_analyze():
        """Unified JSON endpoint for Live Camera Detection and AJAX image uploads."""
        produce_hint = request.form.get("produce_name", "Auto-detect (AI)").strip()
        custom_produce = request.form.get("custom_produce", "").strip()
        source_type = request.form.get("source_type", "camera").strip().lower()
        file = request.files.get("image")

        try:
            _scan_id, payload = process_and_save_scan(
                file_storage=file,
                produce_hint=produce_hint,
                custom_produce=custom_produce,
                source_type=source_type,
            )
            return jsonify({"ok": True, "result": payload}), 200
        except ImageValidationError as exc:
            status_code = 422 if exc.code in ("not_produce", "uncertain_food", "blurry_image") else 400
            return (
                jsonify(
                    {
                        "ok": False,
                        "code": exc.code,
                        "error": exc.message,
                        "details": exc.details,
                    }
                ),
                status_code,
            )
        except ModelUnavailableError as exc:
            return jsonify({"ok": False, "code": "model_unavailable", "error": str(exc)}), 503
        except Exception:
            app.logger.exception("Unexpected error in /api/analyze")
            return (
                jsonify(
                    {
                        "ok": False,
                        "code": "server_error",
                        "error": "An unexpected error occurred while analyzing the image. Please try again.",
                    }
                ),
                500,
            )

    @app.route("/result/<int:scan_id>")
    @login_required
    def result(scan_id: int):
        """Display the detailed scan result, AI probabilities, observations, and recommendations."""
        db = get_db(app)
        scan = db.execute(
            """
            SELECT s.*, u.full_name AS owner_name, u.email AS owner_email
            FROM scans s
            JOIN users u ON u.id = s.user_id
            WHERE s.id = ?
            """,
            (scan_id,),
        ).fetchone()

        if scan is None:
            abort(404)

        if scan["user_id"] != g.user["id"] and g.user["role"] != "admin":
            flash("You do not have permission to view that scan.", "error")
            return redirect(url_for("history"))

        metrics = _safe_json_loads(scan["metrics_json"], {})
        storage_tips = _safe_json_loads(scan["storage_tips_json"], [])
        preservation_tips = _safe_json_loads(scan["preservation_tips_json"], [])
        observations = _safe_json_loads(scan["observations_json"], [])
        class_probs = _safe_json_loads(scan["class_probs_json"], {})

        return render_template(
            "result.html",
            scan=scan,
            metrics=metrics,
            storage_tips=storage_tips,
            preservation_tips=preservation_tips,
            observations=observations,
            class_probs=class_probs,
        )

    @app.route("/scans/<int:scan_id>/report")
    @login_required
    def download_report(scan_id: int):
        """Download a scan report as printable HTML or structured JSON."""
        db = get_db(app)
        scan = db.execute(
            """
            SELECT s.*, u.full_name AS owner_name, u.email AS owner_email
            FROM scans s
            JOIN users u ON u.id = s.user_id
            WHERE s.id = ?
            """,
            (scan_id,),
        ).fetchone()

        if scan is None:
            abort(404)

        if scan["user_id"] != g.user["id"] and g.user["role"] != "admin":
            abort(403)

        metrics = _safe_json_loads(scan["metrics_json"], {})
        storage_tips = _safe_json_loads(scan["storage_tips_json"], [])
        preservation_tips = _safe_json_loads(scan["preservation_tips_json"], [])
        observations = _safe_json_loads(scan["observations_json"], [])
        class_probs = _safe_json_loads(scan["class_probs_json"], {})
        fmt = request.args.get("format", "html").lower()

        if fmt == "json":
            report_data = {
                "report_generated_at": utc_now_iso(),
                "application": "FreshVision AI",
                "scan_id": scan["id"],
                "food_item": scan["detected_food"] or scan["produce_name"],
                "food_category": scan["food_category"],
                "food_confidence_pct": scan["food_confidence"],
                "source_type": scan["source_type"],
                "classification": scan["classification"],
                "confidence_pct": scan["demo_confidence"],
                "is_legacy_demo": bool(scan["is_demo"]),
                "quality_status": scan["quality_status"],
                "model_version": scan["model_version"],
                "class_probabilities_pct": class_probs,
                "summary": scan["analysis_summary"],
                "observations": observations,
                "surface_metrics": metrics,
                "recommendation": scan["recommendation"],
                "storage_tips": storage_tips,
                "preservation_tips": preservation_tips,
                "shelf_life_estimate": scan["shelf_life_estimate"],
                "scanned_at": scan["created_at"],
                "image_dimensions": f"{scan['image_width']}x{scan['image_height']}",
                "disclaimer": AI_DISCLAIMER,
            }
            payload = json.dumps(report_data, indent=2)
            return Response(
                payload,
                mimetype="application/json",
                headers={
                    "Content-Disposition": f'attachment; filename="freshvision-report-{scan["id"]}.json"'
                },
            )

        html_doc = render_template(
            "report.html",
            scan=scan,
            metrics=metrics,
            storage_tips=storage_tips,
            preservation_tips=preservation_tips,
            observations=observations,
            class_probs=class_probs,
            generated_at=utc_now_iso(),
        )
        as_download = request.args.get("download", "1") == "1"
        headers = {}
        if as_download:
            headers["Content-Disposition"] = (
                f'attachment; filename="freshvision-report-{scan["id"]}.html"'
            )
        return Response(html_doc, mimetype="text/html; charset=utf-8", headers=headers)

    @app.route("/history")
    @login_required
    def history():
        """Searchable, filterable, paginated scan history for the current user."""
        db = get_db(app)
        query = request.args.get("q", "").strip()
        status_filter = request.args.get("status", "").strip()
        source_filter = request.args.get("source", "").strip()
        try:
            page = max(1, int(request.args.get("page", "1")))
        except ValueError:
            page = 1

        per_page = app.config["HISTORY_PER_PAGE"]
        where_clauses = ["user_id = ?"]
        params = [g.user["id"]]

        if status_filter in VALID_CLASSES:
            where_clauses.append("classification = ?")
            params.append(status_filter)
        else:
            status_filter = ""

        if source_filter in VALID_SOURCES:
            where_clauses.append("source_type = ?")
            params.append(source_filter)
        else:
            source_filter = ""

        if query:
            like = f"%{query}%"
            where_clauses.append(
                "(produce_name LIKE ? OR detected_food LIKE ? OR original_filename LIKE ?)"
            )
            params.extend([like, like, like])

        where_sql = " AND ".join(where_clauses)

        total_count = db.execute(
            f"SELECT COUNT(*) AS cnt FROM scans WHERE {where_sql}", tuple(params)
        ).fetchone()["cnt"]

        total_pages = max(1, math.ceil(total_count / per_page))
        page = min(page, total_pages)
        offset = (page - 1) * per_page

        scans = db.execute(
            f"""
            SELECT id, produce_name, detected_food, food_confidence, source_type,
                   original_filename, stored_filename, classification, demo_confidence,
                   is_demo, quality_status, shelf_life_estimate, created_at
            FROM scans
            WHERE {where_sql}
            ORDER BY created_at DESC, id DESC
            LIMIT ? OFFSET ?
            """,
            tuple(params + [per_page, offset]),
        ).fetchall()

        return render_template(
            "history.html",
            scans=scans,
            query=query,
            status_filter=status_filter,
            source_filter=source_filter,
            page=page,
            total_pages=total_pages,
            total_count=total_count,
        )

    @app.route("/history/export")
    @login_required
    def export_history_csv():
        """Download the current user's filtered scan history as CSV."""
        db = get_db(app)
        query = request.args.get("q", "").strip()
        status_filter = request.args.get("status", "").strip()
        source_filter = request.args.get("source", "").strip()

        where_clauses = ["user_id = ?"]
        params = [g.user["id"]]

        if status_filter in VALID_CLASSES:
            where_clauses.append("classification = ?")
            params.append(status_filter)
        if source_filter in VALID_SOURCES:
            where_clauses.append("source_type = ?")
            params.append(source_filter)
        if query:
            like = f"%{query}%"
            where_clauses.append(
                "(produce_name LIKE ? OR detected_food LIKE ? OR original_filename LIKE ?)"
            )
            params.extend([like, like, like])

        rows = db.execute(
            f"""
            SELECT id, COALESCE(NULLIF(detected_food, ''), produce_name) AS food,
                   food_category, food_confidence, source_type, classification,
                   demo_confidence, is_demo, quality_status, shelf_life_estimate,
                   original_filename, model_version, created_at
            FROM scans
            WHERE {" AND ".join(where_clauses)}
            ORDER BY created_at DESC, id DESC
            """,
            tuple(params),
        ).fetchall()

        buf = io.StringIO()
        writer = csv.writer(buf)
        writer.writerow(
            [
                "Scan ID",
                "Food Item",
                "Category",
                "Food ID Confidence (%)",
                "Source",
                "Classification",
                "Freshness Confidence (%)",
                "Prediction Type",
                "Quality Status",
                "Estimated Shelf Life",
                "Original Filename",
                "Model Version",
                "Scanned At",
            ]
        )
        for r in rows:
            writer.writerow(
                [
                    r["id"],
                    _csv_safe(r["food"]),
                    _csv_safe(r["food_category"]),
                    round(float(r["food_confidence"] or 0.0), 1),
                    _csv_safe(r["source_type"]),
                    _csv_safe(r["classification"]),
                    round(float(r["demo_confidence"] or 0.0), 1),
                    "Legacy Demo" if r["is_demo"] else "AI Model",
                    _csv_safe(r["quality_status"]),
                    _csv_safe(r["shelf_life_estimate"]),
                    _csv_safe(r["original_filename"]),
                    _csv_safe(r["model_version"]),
                    _csv_safe(r["created_at"]),
                ]
            )

        return Response(
            buf.getvalue(),
            mimetype="text/csv; charset=utf-8",
            headers={"Content-Disposition": 'attachment; filename="freshvision-scan-history.csv"'},
        )

    @app.route("/scans/<int:scan_id>/delete", methods=["POST"])
    @login_required
    def delete_scan(scan_id: int):
        """Delete a scan record and remove its uploaded image from disk."""
        db = get_db(app)
        scan = db.execute(
            "SELECT id, user_id, stored_filename FROM scans WHERE id = ?", (scan_id,)
        ).fetchone()

        if scan is None:
            abort(404)

        if scan["user_id"] != g.user["id"] and g.user["role"] != "admin":
            flash("You do not have permission to delete that scan.", "error")
            return redirect(url_for("history"))

        db.execute("DELETE FROM scans WHERE id = ?", (scan_id,))
        db.commit()

        image_path = Path(app.config["UPLOAD_FOLDER"]) / scan["stored_filename"]
        if image_path.exists():
            image_path.unlink(missing_ok=True)

        flash("Scan record deleted.", "success")
        next_target = request.form.get("next", "")
        if is_safe_redirect(next_target):
            return redirect(next_target)
        return redirect(url_for("history"))

    @app.route("/uploads/<path:filename>")
    @login_required
    def serve_upload(filename: str):
        """Serve uploaded images only to their owner or an administrator."""
        if "/" in filename or "\\" in filename or ".." in filename:
            abort(404)

        db = get_db(app)
        scan = db.execute(
            "SELECT user_id FROM scans WHERE stored_filename = ?", (filename,)
        ).fetchone()

        if scan is None:
            abort(404)

        if scan["user_id"] != g.user["id"] and g.user["role"] != "admin":
            abort(403)

        return send_from_directory(str(app.config["UPLOAD_FOLDER"]), filename)

    # ------------------------------------------------------------------
    # Admin Dashboard Routes
    # ------------------------------------------------------------------

    @app.route("/admin")
    @admin_required
    def admin_dashboard():
        """Admin overview with platform statistics, AI engine status, users, and scans."""
        db = get_db(app)
        stats = get_scan_stats(user_id=None)

        user_counts = db.execute(
            """
            SELECT
                COUNT(*) AS total_users,
                SUM(CASE WHEN is_active = 1 THEN 1 ELSE 0 END) AS active_users,
                SUM(CASE WHEN role = 'admin' THEN 1 ELSE 0 END) AS admin_users
            FROM users
            """
        ).fetchone()

        users = db.execute(
            """
            SELECT
                u.id, u.full_name, u.email, u.role, u.is_active, u.created_at,
                COUNT(s.id) AS scan_count
            FROM users u
            LEFT JOIN scans s ON s.user_id = u.id
            GROUP BY u.id
            ORDER BY u.created_at DESC, u.id DESC
            """
        ).fetchall()

        all_scans = db.execute(
            """
            SELECT
                s.id, s.produce_name, s.detected_food, s.food_confidence, s.source_type,
                s.original_filename, s.stored_filename, s.classification, s.demo_confidence,
                s.is_demo, s.created_at, u.full_name AS owner_name, u.email AS owner_email
            FROM scans s
            JOIN users u ON u.id = s.user_id
            ORDER BY s.created_at DESC, s.id DESC
            LIMIT ?
            """,
            (app.config["ADMIN_SCANS_LIMIT"],),
        ).fetchall()

        using_default_admin = (
            g.user["email"] == "admin@freshvision.local"
            and Config.ADMIN_PASSWORD == "Admin@12345"
        )

        return render_template(
            "admin.html",
            stats=stats,
            user_counts=user_counts,
            users=users,
            all_scans=all_scans,
            using_default_admin=using_default_admin,
            engine_status=get_model_status(app.config["CLIP_MODEL_NAME"]),
        )

    @app.route("/admin/users/<int:user_id>/toggle-status", methods=["POST"])
    @admin_required
    def admin_toggle_user_status(user_id: int):
        """Enable or disable a user account."""
        if user_id == g.user["id"]:
            flash("You cannot deactivate your own administrator account.", "error")
            return redirect(url_for("admin_dashboard"))

        db = get_db(app)
        user = db.execute(
            "SELECT id, full_name, is_active FROM users WHERE id = ?", (user_id,)
        ).fetchone()

        if user is None:
            abort(404)

        new_status = 0 if user["is_active"] == 1 else 1
        db.execute(
            "UPDATE users SET is_active = ? WHERE id = ?", (new_status, user_id)
        )
        db.commit()

        state_word = "activated" if new_status == 1 else "deactivated"
        flash(f"Account for {user['full_name']} has been {state_word}.", "success")
        return redirect(url_for("admin_dashboard"))

    @app.route("/admin/users/<int:user_id>/toggle-role", methods=["POST"])
    @admin_required
    def admin_toggle_user_role(user_id: int):
        """Promote a standard user to admin or demote an admin to user."""
        if user_id == g.user["id"]:
            flash("You cannot remove your own administrator role.", "error")
            return redirect(url_for("admin_dashboard"))

        db = get_db(app)
        user = db.execute(
            "SELECT id, full_name, role FROM users WHERE id = ?", (user_id,)
        ).fetchone()

        if user is None:
            abort(404)

        new_role = "user" if user["role"] == "admin" else "admin"
        db.execute("UPDATE users SET role = ? WHERE id = ?", (new_role, user_id))
        db.commit()

        flash(f"Updated role for {user['full_name']} to {new_role}.", "success")
        return redirect(url_for("admin_dashboard"))

    # ------------------------------------------------------------------
    # Error Handlers
    # ------------------------------------------------------------------

    @app.errorhandler(404)
    def page_not_found(_error):
        if _is_api_request():
            return jsonify({"ok": False, "code": "not_found", "error": "Endpoint not found."}), 404
        return render_template("errors/404.html"), 404

    @app.errorhandler(413)
    def file_too_large(_error):
        msg = "That file is too large. Maximum allowed upload size is 5 MB."
        if _is_api_request():
            return jsonify({"ok": False, "code": "file_too_large", "error": msg}), 413
        flash(msg, "error")
        return render_template("errors/413.html"), 413

    return app


app = create_app()

if __name__ == "__main__":
    import os

    debug_mode = os.environ.get("FLASK_DEBUG", "false").lower() in ("1", "true", "yes")
    host = os.environ.get("HOST", "127.0.0.1")
    port = int(os.environ.get("PORT", "5000"))
    app.run(host=host, port=port, debug=debug_mode)
