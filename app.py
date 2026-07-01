import os
from flask import Flask

from database import init_db
from routes import api_bp, main_bp


def create_app():
    app = Flask(__name__)
    app.config["SECRET_KEY"] = os.environ.get("SECRET_KEY", "signbridge-ai-dev-key")
    app.config["DATABASE_PATH"] = os.path.join(os.path.dirname(__file__), "signbridge.db")

    init_db(app.config["DATABASE_PATH"])
    app.register_blueprint(main_bp)
    app.register_blueprint(api_bp)
    return app


app = create_app()


if __name__ == "__main__":
    app.run(debug=True, host="0.0.0.0", port=5000)
