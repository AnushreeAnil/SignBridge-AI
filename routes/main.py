from flask import Blueprint, current_app, render_template, request

from database import create_session, get_dashboard_stats, get_recent_sessions
from utils.sign_library import SignLibrary

main_bp = Blueprint("main", __name__)


@main_bp.route("/")
def index():
    return render_template("index.html")


@main_bp.route("/about")
def about():
    return render_template("about.html")


@main_bp.route("/detect")
def detect():
    session_id = request.args.get("session_id") or create_session(current_app.config["DATABASE_PATH"])
    return render_template("detect.html", session_id=session_id)


@main_bp.route("/learn")
def learn():
    library = SignLibrary()
    return render_template("learn.html", letters=library.get_all())


@main_bp.route("/dashboard")
def dashboard():
    stats = get_dashboard_stats(current_app.config["DATABASE_PATH"])
    recent_sessions = get_recent_sessions(current_app.config["DATABASE_PATH"], limit=8)
    return render_template("dashboard.html", stats=stats, recent_sessions=recent_sessions)
