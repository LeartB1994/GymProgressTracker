import os
from flask import Flask, render_template
from flask_sqlalchemy import SQLAlchemy
from flask_login import LoginManager
from flask_wtf import CSRFProtect

db = SQLAlchemy()
login = LoginManager()
csrf = CSRFProtect()


def create_app(overrides=None):
    app = Flask(__name__, instance_relative_config=True)
    app.config.from_object("config.Config")
    if overrides:
        app.config.update(overrides)
    os.makedirs(app.instance_path, exist_ok=True)
    if not app.config.get("SQLALCHEMY_DATABASE_URI"):
        app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///" + os.path.join(app.instance_path, "setwise.db")
    os.makedirs(os.path.join(app.static_folder, "uploads"), exist_ok=True)

    db.init_app(app)
    login.init_app(app)
    csrf.init_app(app)
    login.login_view = "main.login"
    login.login_message = "Log in to continue."

    from . import models  # noqa: F401
    from .routes import bp
    app.register_blueprint(bp)

    @app.cli.command("init-db")
    def init_db():
        """Create tables and load the exercise library + achievements."""
        from .seed_data import seed
        db.create_all()
        seed()
        print("Database ready.")

    for code, msg in ((403, "You can't open that."), (404, "We couldn't find that page."),
                      (413, "That file is too large (2 MB max)."), (500, "Something went wrong on our side.")):
        app.register_error_handler(code, lambda e, code=code, msg=msg: (render_template("error.html", code=code, msg=msg), code))

    with app.app_context():
        from .seed_data import seed
        db.create_all()
        seed()
    return app
