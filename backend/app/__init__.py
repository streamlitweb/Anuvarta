import logging

from flask import Flask, jsonify

from app.config import Config
from app.extensions import db, migrate, jwt, cors
from app.utils.errors import AppError


def create_app(config_class=Config):
    app = Flask(__name__)
    app.config.from_object(config_class)

    db.init_app(app)
    migrate.init_app(app, db)
    jwt.init_app(app)
    cors.init_app(app, origins=app.config["CORS_ORIGINS"], supports_credentials=True)

    logging.basicConfig(level=logging.INFO)

    from app.models import (  # noqa: F401
        User,
        Profile,
        Interest,
        UserInterest,
        ConnectionRequest,
        Connection,
        Message,
        ProfileTrust,
    )

    from app.routes.auth import bp as auth_bp
    from app.routes.profile import bp as profile_bp
    from app.routes.matches import bp as matches_bp
    from app.routes.connections import bp as connections_bp
    from app.routes.chats import bp as chats_bp

    app.register_blueprint(auth_bp)
    app.register_blueprint(profile_bp)
    app.register_blueprint(matches_bp)
    app.register_blueprint(connections_bp)
    app.register_blueprint(chats_bp)

    @app.errorhandler(AppError)
    def handle_app_error(err):
        return jsonify(err.to_dict()), err.status_code

    @app.errorhandler(404)
    def handle_404(err):
        return jsonify({"error": "Resource not found."}), 404

    @app.errorhandler(500)
    def handle_500(err):
        app.logger.exception("Unhandled server error")
        return jsonify({"error": "Internal server error."}), 500

    @app.get("/api/health")
    def health():
        return jsonify({"status": "ok"}), 200

    return app
