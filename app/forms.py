from flask_wtf import FlaskForm
from wtforms import StringField, PasswordField
from wtforms.validators import DataRequired, Email, EqualTo, Length, Regexp, ValidationError
from .models import User


class RegisterForm(FlaskForm):
    username = StringField("Username", validators=[DataRequired(), Length(3, 32),
               Regexp(r"^[A-Za-z0-9_.-]+$", message="Use letters, numbers, dot, dash or underscore.")])
    email = StringField("Email", validators=[DataRequired(), Email(), Length(max=120)])
    password = PasswordField("Password", validators=[DataRequired(), Length(8, 128, message="Use at least 8 characters.")])
    confirm = PasswordField("Confirm password", validators=[DataRequired(), EqualTo("password", message="Passwords don't match.")])

    def validate_username(self, f):
        if User.query.filter(User.username.ilike(f.data.strip())).first():
            raise ValidationError("That username is taken.")

    def validate_email(self, f):
        if User.query.filter_by(email=f.data.strip().lower()).first():
            raise ValidationError("An account with that email already exists.")


class LoginForm(FlaskForm):
    identifier = StringField("Username or email", validators=[DataRequired()])
    password = PasswordField("Password", validators=[DataRequired()])


class PasswordForm(FlaskForm):
    current = PasswordField("Current password", validators=[DataRequired()])
    new = PasswordField("New password", validators=[DataRequired(), Length(8, 128, message="Use at least 8 characters.")])
    confirm = PasswordField("Confirm new password", validators=[DataRequired(), EqualTo("new", message="Passwords don't match.")])
