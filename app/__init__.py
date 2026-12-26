import os
import click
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
    os.makedirs(os.path.join(app.static_folder, "uploads", "exercises"), exist_ok=True)

    db.init_app(app)
    login.init_app(app)
    csrf.init_app(app)
    login.login_view = "main.login"
    login.login_message = "Log in to continue."

    from . import models  # noqa: F401
    from .routes import bp
    app.register_blueprint(bp)
    from .admin import admin_bp
    app.register_blueprint(admin_bp)
    from .coach import coach_bp
    app.register_blueprint(coach_bp)

    @app.cli.command("init-db")
    def init_db():
        """Create tables and load the exercise library + achievements."""
        from .seed_data import seed
        db.create_all()
        upgrade_schema()
        seed()
        print("Database ready.")

    @app.cli.command("clear-builtin-photos")
    @click.option("--dry-run", is_flag=True, help="Only show how many would change.")
    @click.option("--yes", is_flag=True, help="Don't ask for confirmation.")
    def clear_builtin_photos(dry_run, yes):
        """Remove uploaded photos from built-in exercises so the drawn illustrations are shown. Custom exercises are untouched."""
        from .exercise_media import clear_builtin_photos as run
        n = run(dry_run=True)
        print("%d built-in exercise photo(s) would be removed." % n)
        if dry_run or not n:
            return
        if not yes and not click.confirm("Remove them? Custom exercises and all workout data stay as they are."):
            return
        print("Removed %d photo(s)." % run())

    @app.cli.command("exercise-report")
    def exercise_report():
        """Show how many exercises exist, which have an animation, and possible duplicates."""
        from collections import Counter
        from .models import Exercise, User
        from .figure import has
        rows = Exercise.query.all()
        built, custom = [e for e in rows if e.user_id is None], [e for e in rows if e.user_id is not None]
        owners = Counter(e.user_id for e in custom)
        names = {u.id: u.username for u in User.query.filter(User.id.in_(list(owners) or [0]))}
        print("Total exercises: %d  (built-in %d, custom %d)" % (len(rows), len(built), len(custom)))
        for uid, n in owners.most_common():
            print("   custom by %-20s %d" % (names.get(uid, "user %s" % uid), n))
        print("With a movement animation: %d  | without: %d" % (sum(1 for e in rows if e.art and has(e.art)), sum(1 for e in rows if not (e.art and has(e.art)))))
        low = Counter(e.name.lower() for e in rows)
        dups = [n for n, c in low.items() if c > 1]
        print("Same name used more than once: %s" % (", ".join(dups) or "none"))
        art = Counter(e.art for e in built if e.art)
        print("Built-in rows sharing one illustration (possible duplicates): %s" % (", ".join("%s x%d" % (k, c) for k, c in art.items() if c > 1) or "none"))

    @app.cli.command("create-admin")
    @click.option("--username", prompt=True)
    @click.option("--email", prompt=True)
    @click.password_option(help="Prompted, never stored in your shell history.")
    def create_admin(username, email, password):
        """Create a new admin account (the password is prompted, never hardcoded)."""
        from .models import User, Profile
        username, email = username.strip(), email.strip().lower()
        if len(password) < 10:
            raise click.ClickException("Admin passwords need at least 10 characters.")
        if User.query.filter(User.username.ilike(username)).first() or User.query.filter_by(email=email).first():
            raise click.ClickException("That username or email already exists. Use make-admin to promote an existing user.")
        u = User(username=username, email=email, is_admin=True)
        u.set_password(password)
        u.profile = Profile(display_name=username, onboarded=True)
        db.session.add(u)
        db.session.commit()
        print("Admin '%s' created." % username)

    @app.cli.command("make-admin")
    @click.argument("username")
    def make_admin(username):
        """Give an existing user admin rights."""
        from .models import User
        u = User.query.filter(User.username.ilike(username)).first()
        if not u:
            raise click.ClickException("No user named '%s'." % username)
        u.is_admin = True
        db.session.commit()
        print("%s is now an admin." % u.username)

    @app.cli.command("remove-admin")
    @click.argument("username")
    def remove_admin(username):
        """Remove admin rights from a user."""
        from .models import User
        u = User.query.filter(User.username.ilike(username)).first()
        if not u:
            raise click.ClickException("No user named '%s'." % username)
        u.is_admin = False
        db.session.commit()
        print("%s is no longer an admin." % u.username)

    for code, msg in ((403, "You can't open that."), (404, "We couldn't find that page."),
                      (413, "That file is too large (2 MB max)."), (500, "Something went wrong on our side.")):
        app.register_error_handler(code, lambda e, code=code, msg=msg: (render_template("error.html", code=code, msg=msg), code))

    with app.app_context():
        from .seed_data import seed
        db.create_all()
        upgrade_schema()
        seed()
    return app


def upgrade_schema():
    """Add columns introduced after the first release to existing databases (create_all never alters tables)."""
    from sqlalchemy import inspect, text
    have = {c["name"] for c in inspect(db.engine).get_columns("users")}
    stmts = []
    if "is_admin" not in have:
        stmts.append("ALTER TABLE users ADD COLUMN is_admin BOOLEAN NOT NULL DEFAULT 0")
    if "last_login_at" not in have:
        stmts.append("ALTER TABLE users ADD COLUMN last_login_at DATETIME NULL")
    if "last_seen_at" not in have:
        stmts.append("ALTER TABLE users ADD COLUMN last_seen_at DATETIME NULL")
    ex_cols = {c["name"] for c in inspect(db.engine).get_columns("exercises")}
    if "image" not in ex_cols:
        stmts.append("ALTER TABLE exercises ADD COLUMN image VARCHAR(80) NULL")
    if "link_url" not in ex_cols:
        stmts.append("ALTER TABLE exercises ADD COLUMN link_url VARCHAR(300) NULL")
    for col, ddl in (("art", "VARCHAR(60)"), ("difficulty", "VARCHAR(20)"), ("main_muscles", "VARCHAR(120)"), ("other_muscles", "VARCHAR(120)"), ("summary", "VARCHAR(300)"), ("tips", "TEXT")):
        if col not in ex_cols:
            stmts.append("ALTER TABLE exercises ADD COLUMN %s %s NULL" % (col, ddl))
    if "ai_consent_at" not in {c["name"] for c in inspect(db.engine).get_columns("profiles")}:
        stmts.append("ALTER TABLE profiles ADD COLUMN ai_consent_at DATETIME NULL")
    with db.engine.begin() as conn:
        for q in stmts:
            conn.execute(text(q))
