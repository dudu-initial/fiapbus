from flask import Flask

from .web import web


def create_app() -> Flask:
    app = Flask(__name__)
    app.config["SECRET_KEY"] = "fiapbus-dev-secret"
    app.register_blueprint(web)
    return app

