from datetime import datetime, date
from flask_login import UserMixin
from werkzeug.security import generate_password_hash, check_password_hash
from sqlalchemy import UniqueConstraint, CheckConstraint
from . import db, login


class User(UserMixin, db.Model):
    __tablename__ = "users"
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(32), unique=True, nullable=False, index=True)
    email = db.Column(db.String(120), unique=True, nullable=False, index=True)
    password_hash = db.Column(db.String(255), nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow, nullable=False)
    is_admin = db.Column(db.Boolean, default=False, nullable=False, server_default="0")
    last_login_at = db.Column(db.DateTime)   # last time they typed their password
    last_seen_at = db.Column(db.DateTime)    # last visit (updated at most hourly)
    profile = db.relationship("Profile", uselist=False, backref="user", cascade="all, delete-orphan")
    workouts = db.relationship("Workout", backref="user", cascade="all, delete-orphan")
    measurements = db.relationship("Measurement", backref="user", cascade="all, delete-orphan")
    goals = db.relationship("Goal", backref="user", cascade="all, delete-orphan")
    custom_exercises = db.relationship("Exercise", backref="owner", cascade="all, delete-orphan")
    earned = db.relationship("UserAchievement", backref="user", cascade="all, delete-orphan")
    reports = db.relationship("CoachReport", backref="user", cascade="all, delete-orphan")
    favorites = db.relationship("ExerciseFavorite", backref="user", cascade="all, delete-orphan")

    def set_password(self, pw):
        self.password_hash = generate_password_hash(pw)

    def check_password(self, pw):
        return check_password_hash(self.password_hash, pw)


@login.user_loader
def load_user(uid):
    return db.session.get(User, int(uid))


class Profile(db.Model):
    __tablename__ = "profiles"
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id"), unique=True, nullable=False)
    display_name = db.Column(db.String(60), nullable=False)
    age = db.Column(db.Integer)
    height_cm = db.Column(db.Float)
    experience = db.Column(db.String(20))
    goal_text = db.Column(db.String(60))
    units = db.Column(db.String(10), default="metric", nullable=False)
    theme = db.Column(db.String(10), default="dark", nullable=False)
    weekly_target = db.Column(db.Integer, default=3, nullable=False)
    avatar = db.Column(db.String(80))
    onboarded = db.Column(db.Boolean, default=False, nullable=False)
    ai_consent_at = db.Column(db.DateTime)


class Exercise(db.Model):
    __tablename__ = "exercises"
    __table_args__ = (UniqueConstraint("user_id", "name", name="uq_exercise_user_name"),)
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=True, index=True)  # NULL = built-in
    name = db.Column(db.String(80), nullable=False)
    muscle_group = db.Column(db.String(20), nullable=False, index=True)
    equipment = db.Column(db.String(40), default="Bodyweight")
    instructions = db.Column(db.Text)
    image = db.Column(db.String(80))       # small thumbnail in static/uploads/exercises/
    link_url = db.Column(db.String(300))   # optional how-to link (http/https only)
    art = db.Column(db.String(60))  # key of the built-in animated illustration
    difficulty = db.Column(db.String(20))   # Beginner | Intermediate | Advanced
    main_muscles = db.Column(db.String(120))   # comma-separated body-map regions
    other_muscles = db.Column(db.String(120))
    summary = db.Column(db.String(300))     # what it is and why pick it
    tips = db.Column(db.Text)               # form cues, one per line


class Workout(db.Model):
    __tablename__ = "workouts"
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False, index=True)
    name = db.Column(db.String(80), nullable=False)
    date = db.Column(db.Date, nullable=False, default=date.today, index=True)
    duration_min = db.Column(db.Integer)
    notes = db.Column(db.Text)
    is_template = db.Column(db.Boolean, default=False, nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    exercises = db.relationship("WorkoutExercise", backref="workout", cascade="all, delete-orphan",
                                order_by="WorkoutExercise.position")


class WorkoutExercise(db.Model):
    __tablename__ = "workout_exercises"
    id = db.Column(db.Integer, primary_key=True)
    workout_id = db.Column(db.Integer, db.ForeignKey("workouts.id"), nullable=False, index=True)
    exercise_id = db.Column(db.Integer, db.ForeignKey("exercises.id"), nullable=False, index=True)
    position = db.Column(db.Integer, default=0, nullable=False)
    notes = db.Column(db.String(300))
    exercise = db.relationship("Exercise")
    sets = db.relationship("SetEntry", backref="workout_exercise", cascade="all, delete-orphan",
                           order_by="SetEntry.set_no")


class SetEntry(db.Model):
    __tablename__ = "sets"
    __table_args__ = (CheckConstraint("reps > 0", name="ck_reps_pos"), CheckConstraint("weight_kg >= 0", name="ck_w_nonneg"))
    id = db.Column(db.Integer, primary_key=True)
    workout_exercise_id = db.Column(db.Integer, db.ForeignKey("workout_exercises.id"), nullable=False, index=True)
    set_no = db.Column(db.Integer, nullable=False)
    reps = db.Column(db.Integer, nullable=False)
    weight_kg = db.Column(db.Float, nullable=False, default=0)
    rest_sec = db.Column(db.Integer)


class Measurement(db.Model):
    __tablename__ = "measurements"
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False, index=True)
    date = db.Column(db.Date, nullable=False, default=date.today, index=True)
    weight_kg = db.Column(db.Float)
    chest_cm = db.Column(db.Float)
    waist_cm = db.Column(db.Float)
    hips_cm = db.Column(db.Float)
    arms_cm = db.Column(db.Float)
    thighs_cm = db.Column(db.Float)
    calves_cm = db.Column(db.Float)
    body_fat = db.Column(db.Float)


class Goal(db.Model):
    __tablename__ = "goals"
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False, index=True)
    kind = db.Column(db.String(20), nullable=False)  # weight|lift|workouts|weekly|streak
    target = db.Column(db.Float, nullable=False)     # kg for weight/lift, else a count
    exercise_id = db.Column(db.Integer, db.ForeignKey("exercises.id"))
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    achieved_at = db.Column(db.DateTime)
    exercise = db.relationship("Exercise")


class Achievement(db.Model):
    __tablename__ = "achievements"
    id = db.Column(db.Integer, primary_key=True)
    code = db.Column(db.String(30), unique=True, nullable=False)
    name = db.Column(db.String(60), nullable=False)
    description = db.Column(db.String(160), nullable=False)
    icon = db.Column(db.String(8), default="★")


class UserAchievement(db.Model):
    __tablename__ = "user_achievements"
    __table_args__ = (UniqueConstraint("user_id", "achievement_id", name="uq_user_ach"),)
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False, index=True)
    achievement_id = db.Column(db.Integer, db.ForeignKey("achievements.id"), nullable=False)
    earned_at = db.Column(db.DateTime, default=datetime.utcnow)
    achievement = db.relationship("Achievement")


class ExerciseFavorite(db.Model):
    __tablename__ = "exercise_favorites"
    __table_args__ = (UniqueConstraint("user_id", "exercise_id", name="uq_fav"),)
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False, index=True)
    exercise_id = db.Column(db.Integer, db.ForeignKey("exercises.id"), nullable=False)


class CoachReport(db.Model):
    __tablename__ = "coach_reports"
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False, index=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow, nullable=False, index=True)
    period_days = db.Column(db.Integer, nullable=False)
    focus = db.Column(db.String(200), nullable=False, default="")
    question = db.Column(db.String(500))
    response = db.Column(db.Text, nullable=False)
    model = db.Column(db.String(60))
    input_tokens = db.Column(db.Integer)
    output_tokens = db.Column(db.Integer)
