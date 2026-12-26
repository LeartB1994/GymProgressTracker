"""Admin area: account management plus a READ-ONLY view of each user's training data. Admins cannot edit anyone's workouts."""
import csv, io, os, secrets
from collections import defaultdict
from datetime import date, datetime, timedelta
from functools import wraps
from flask import Blueprint, render_template, request, redirect, url_for, flash, abort, current_app, jsonify, Response
from flask_login import login_required, current_user
from sqlalchemy import func, or_, and_
from . import db
from .models import User, Workout, Exercise
from . import exercise_media as M
from . import services as S

admin_bp = Blueprint("admin", __name__, url_prefix="/admin")
PER_PAGE = 25


def admin_required(f):
    @wraps(f)
    def wrapper(*a, **k):
        if not current_user.is_admin:
            abort(404)  # don't reveal that the page exists
        return f(*a, **k)
    return login_required(wrapper)


FILTERS = [("all", "All users"), ("never_login", "Never logged in"), ("no_workouts", "No workouts"),
           ("inactive30", "Inactive 30+ days"), ("admins", "Admins")]
SORTS = [("newest", "Newest first"), ("oldest", "Oldest first"), ("workouts", "Most workouts"), ("last_login", "Last login"),
         ("last_seen", "Last seen"), ("last_workout", "Last workout"), ("name", "Username A-Z")]
RANGES = {"7": 7, "30": 30, "90": 90, "180": 180, "365": 365, "all": 0}


def user_query(q, show, sort):
    """Users with workout count + last workout date, filtered and sorted. Missing dates always sort last."""
    wc = (db.session.query(Workout.user_id.label("uid"), func.count(Workout.id).label("n"), func.max(Workout.date).label("last"))
          .group_by(Workout.user_id).subquery())
    base = db.session.query(User, wc.c.n, wc.c.last).outerjoin(wc, wc.c.uid == User.id)
    if q:
        base = base.filter(or_(User.username.ilike("%" + q + "%"), User.email.ilike("%" + q + "%")))
    cutoff = date.today() - timedelta(days=30)
    if show == "never_login":
        base = base.filter(User.last_login_at.is_(None))
    elif show == "no_workouts":
        base = base.filter(wc.c.n.is_(None))
    elif show == "inactive30":  # no workout in 30+ days, or none ever on an account older than 30 days
        base = base.filter(or_(wc.c.last < cutoff, and_(wc.c.last.is_(None), User.created_at < datetime.combine(cutoff, datetime.min.time()))))
    elif show == "admins":
        base = base.filter(User.is_admin.is_(True))
    order = {"newest": [User.created_at.desc()], "oldest": [User.created_at.asc()],
             "workouts": [func.coalesce(wc.c.n, 0).desc(), User.created_at.desc()],
             "last_login": [User.last_login_at.is_(None), User.last_login_at.desc()],
             "last_seen": [User.last_seen_at.is_(None), User.last_seen_at.desc()],
             "last_workout": [wc.c.last.is_(None), wc.c.last.desc()],
             "name": [func.lower(User.username)]}[sort]
    return base.order_by(*order)


def list_params():
    q = request.args.get("q", "").strip()
    show = request.args.get("show", "all")
    sort = request.args.get("sort", "newest")
    return q, show if show in dict(FILTERS) else "all", sort if sort in dict(SORTS) else "newest"


@admin_bp.route("/")
@admin_required
def index():
    q, show, sort = list_params()
    page = max(1, int(request.args["page"])) if request.args.get("page", "").isdigit() else 1
    query = user_query(q, show, sort)
    total = query.count()
    rows = query.offset((page - 1) * PER_PAGE).limit(PER_PAGE).all()
    now = datetime.utcnow()
    stats = dict(users=User.query.count(), workouts=Workout.query.count(),
                 new7=User.query.filter(User.created_at >= now - timedelta(days=7)).count(),
                 active30=db.session.query(func.count(func.distinct(Workout.user_id))).filter(Workout.date >= date.today() - timedelta(days=30)).scalar())
    return render_template("admin.html", rows=rows, stats=stats, q=q, show=show, sort=sort, filters=FILTERS, sorts=SORTS,
                           page=page, pages=max(1, -(-total // PER_PAGE)), total=total)


def csv_safe(v):
    v = "" if v is None else str(v)
    return "'" + v if v[:1] in ("=", "+", "-", "@", "\t", "\r") else v  # stop spreadsheet formula injection


@admin_bp.route("/users.csv")
@admin_required
def users_csv():
    q, show, sort = list_params()
    out = io.StringIO()
    w = csv.writer(out)
    w.writerow(["id", "username", "email", "joined", "last_login", "last_seen", "workouts", "last_workout", "is_admin"])
    for u, n, last in user_query(q, show, sort).all():
        w.writerow([u.id, csv_safe(u.username), csv_safe(u.email), u.created_at.date().isoformat(),
                    u.last_login_at.date().isoformat() if u.last_login_at else "", u.last_seen_at.date().isoformat() if u.last_seen_at else "",
                    n or 0, last.isoformat() if last else "", "yes" if u.is_admin else "no"])
    return Response(out.getvalue(), mimetype="text/csv", headers={"Content-Disposition": "attachment; filename=setwise-users.csv"})


# ---------- overview charts ----------
def overview_data(weeks):
    today = date.today()
    first = S.monday(today) - timedelta(weeks=weeks - 1)
    wk_list = [first + timedelta(weeks=i) for i in range(weeks)]
    signups = {w: 0 for w in wk_list}
    created = {}
    for uid, c in db.session.query(User.id, User.created_at):
        created[uid] = c.date()
        if S.monday(c.date()) in signups:
            signups[S.monday(c.date())] += 1
    days = min(weeks * 7, 90)
    d0 = today - timedelta(days=days - 1)
    active = {w: set() for w in wk_list}
    per_day = defaultdict(int)
    per_user = defaultdict(int)
    for uid, d in db.session.query(Workout.user_id, Workout.date):
        per_user[uid] += 1
        if S.monday(d) in active:
            active[S.monday(d)].add(uid)
        if d0 <= d <= today:
            per_day[d] += 1
    day_list = [d0 + timedelta(days=i) for i in range(days)]

    def funnel(ids):
        n = len(ids)
        one, two = sum(1 for i in ids if per_user.get(i, 0) >= 1), sum(1 for i in ids if per_user.get(i, 0) >= 2)
        pct = lambda x: round(x / n * 100) if n else None
        return dict(registered=n, first=one, second=two, first_pct=pct(one), second_pct=pct(two),
                    second_of_first=round(two / one * 100) if one else None)

    week_ago = today - timedelta(days=7)
    return dict(weeks=[w.isoformat() for w in wk_list], signups=[signups[w] for w in wk_list], active=[len(active[w]) for w in wk_list],
                days=[d.isoformat() for d in day_list], per_day=[per_day.get(d, 0) for d in day_list],
                retention_all=funnel(list(created)), retention_7d=funnel([i for i, c in created.items() if c <= week_ago]))


@admin_bp.route("/overview")
@admin_required
def overview():
    return render_template("admin_overview.html")


@admin_bp.route("/api/overview")
@admin_required
def api_overview():
    weeks = int(request.args["weeks"]) if request.args.get("weeks", "").isdigit() and int(request.args["weeks"]) in (8, 12, 26, 52) else 12
    return jsonify(overview_data(weeks))


def target_user(uid):
    u = db.session.get(User, uid)
    if u is None:
        abort(404)
    return u


@admin_bp.route("/users/<int:uid>/reset-password", methods=["POST"])
@admin_required
def reset_password(uid):
    u = target_user(uid)
    if u.is_admin:
        flash("Admin passwords can't be reset here. Use the command line.", "error")
        return redirect(url_for("admin.index"))
    temp = secrets.token_urlsafe(9)
    u.set_password(temp)
    db.session.commit()
    # Rendered directly (no redirect, no session storage) so the password is shown once and never kept.
    return render_template("admin_reset.html", user=u, temp=temp)


@admin_bp.route("/users/<int:uid>/delete", methods=["POST"])
@admin_required
def delete_user(uid):
    u = target_user(uid)
    if u.id == current_user.id or u.is_admin:
        flash("Admin accounts can't be deleted here.", "error")
    elif request.form.get("confirm", "").strip() != u.username:
        flash("Type the exact username to confirm the deletion.", "error")
    else:
        avatar = u.profile.avatar if u.profile else None
        ex_images = [e.image for e in u.custom_exercises if e.image]
        name = u.username
        db.session.delete(u)
        db.session.commit()
        for img in ex_images:
            M.delete_image(img)
        if avatar:
            try:
                os.remove(os.path.join(current_app.static_folder, "uploads", avatar))
            except OSError:
                pass
        flash("Deleted %s and all of their data." % name, "ok")
    return redirect(url_for("admin.index"))


@admin_bp.app_template_filter("kg")
def f_kg(v):
    return "{:,.1f}".format(v).rstrip("0").rstrip(".") if v is not None else "–"


@admin_bp.route("/users/<int:uid>")
@admin_required
def user_detail(uid):
    u = target_user(uid)
    rows = S.set_rows(uid)
    cur, longest = S.streaks(S.workout_dates(uid))
    best, events = S.personal_records(rows)
    ex = {}
    for r in rows:
        e = ex.setdefault(r["ex_id"], dict(name=r["ex"], group=r["group"], wids=set(), sets=0, vol=0.0))
        e["wids"].add(r["wid"])
        e["sets"] += 1
        e["vol"] += r["reps"] * r["w"]
    exercises = sorted(ex.items(), key=lambda kv: -len(kv[1]["wids"]))
    workouts = Workout.query.filter_by(user_id=uid).order_by(Workout.date.desc(), Workout.id.desc()).limit(50).all()
    stats = dict(workouts=Workout.query.filter_by(user_id=uid).count(), sets=len(rows), volume=sum(r["reps"] * r["w"] for r in rows),
                 streak=cur, longest=longest)
    prs = sorted(best.items(), key=lambda kv: kv[1]["ex"])
    return render_template("admin_user.html", u=u, stats=stats, prs=prs, events=list(reversed(events))[:25], exercises=exercises,
                           workouts=workouts, totals=S.workout_totals, groups={k: v["group"] for k, v in ex.items()}, shown=len(workouts))


@admin_bp.route("/users/<int:uid>/workouts/<int:wid>")
@admin_required
def user_workout(uid, wid):
    u = target_user(uid)
    w = db.session.get(Workout, wid)
    if w is None or w.user_id != uid:
        abort(404)
    return render_template("admin_workout.html", u=u, w=w, t=S.workout_totals(w))


@admin_bp.route("/api/users/<int:uid>/progress")
@admin_required
def user_progress(uid):
    target_user(uid)
    days = RANGES.get(request.args.get("range", "30"), 30)
    ex = int(request.args["exercise"]) if request.args.get("exercise", "").isdigit() else None
    data = S.progress_data(uid, days, ex, "metric")
    if ex is None and data["exercises"]:
        ex = data["exercises"][0]["id"]
        data = S.progress_data(uid, days, ex, "metric")
    data["selected"] = ex
    return jsonify(data)


# ---------- built-in exercise library (images, how-to links, instructions) ----------
@admin_bp.route("/exercises")
@admin_required
def exercises_list():
    q = request.args.get("q", "").strip()
    g = request.args.get("group", "")
    query = Exercise.query.filter(Exercise.user_id.is_(None))
    if g in S.GROUPS:
        query = query.filter_by(muscle_group=g)
    if q:
        query = query.filter(Exercise.name.ilike("%" + q + "%"))
    items = query.order_by(Exercise.muscle_group, Exercise.name).all()
    return render_template("admin_exercises.html", items=items, groups=S.GROUPS, q=q, g=g,
                           with_image=sum(1 for e in items if e.image), with_link=sum(1 for e in items if e.link_url))


@admin_bp.route("/exercises/<int:eid>/edit", methods=["GET", "POST"])
@admin_required
def exercise_edit(eid):
    ex = db.session.get(Exercise, eid)
    if ex is None or ex.user_id is not None:
        abort(404)  # only built-in exercises are edited here; users manage their own
    if request.method == "POST":
        err = M.apply_form(ex, request.form, request.files, None)
        if err:
            flash(err, "error")
            db.session.rollback()
        else:
            db.session.commit()
            flash("%s updated." % ex.name, "ok")
            return redirect(url_for("admin.exercises_list", group=ex.muscle_group))
    from .routes import form_ctx
    return render_template("exercise_form.html", ex=ex, action=url_for("admin.exercise_edit", eid=ex.id),
                           back=url_for("admin.exercises_list"), admin=True, creating=False, **form_ctx(ex))


@admin_bp.route("/exercises/clear-photos", methods=["POST"])
@admin_required
def clear_photos():
    n = M.clear_builtin_photos()
    flash("Removed %d uploaded photo%s from built-in exercises. The drawn illustrations are now shown." % (n, "" if n == 1 else "s") if n else "No uploaded photos to remove on built-in exercises.", "ok")
    return redirect(url_for("admin.exercises_list"))
