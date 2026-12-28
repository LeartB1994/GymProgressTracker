import calendar as cal
import csv, io, os, uuid
from datetime import date, datetime, timedelta
from urllib.parse import urlparse
from flask import (Blueprint, render_template, redirect, url_for, request, flash, jsonify, abort,
                   Response, current_app)
from flask_login import login_user, logout_user, login_required, current_user
from sqlalchemy import or_
from . import db
from .forms import RegisterForm, LoginForm, PasswordForm
from .models import (User, Profile, Exercise, ExerciseFavorite, Workout, WorkoutExercise, SetEntry, Measurement, Goal,
                     Achievement, UserAchievement)
from . import services as S
from . import exercise_media as M
from . import bodymap as BM
from . import figure as FG

bp = Blueprint("main", __name__)
RANGES = {"7": 7, "30": 30, "90": 90, "180": 180, "365": 365, "all": 0}
RANGE_LABELS = [("7", "7 days"), ("30", "30 days"), ("90", "90 days"), ("180", "6 months"), ("365", "1 year"), ("all", "All time")]
MEASURES = [("weight_kg", "Body weight", "w"), ("chest_cm", "Chest", "l"), ("waist_cm", "Waist", "l"), ("hips_cm", "Hips", "l"),
            ("arms_cm", "Arms", "l"), ("thighs_cm", "Thighs", "l"), ("calves_cm", "Calves", "l"), ("body_fat", "Body fat", "%")]


# ---------- helpers ----------
def fnum(v, lo, hi):
    try:
        f = float(str(v).strip().replace(",", "."))
    except (TypeError, ValueError):
        return None
    return f if f == f and lo <= f <= hi else None


def fmt(v):
    return ("%.1f" % v).rstrip("0").rstrip(".")


def units():
    return current_user.profile.units


def owned(model, oid):
    obj = db.session.get(model, oid)
    if obj is None or obj.user_id != current_user.id:
        abort(404)
    return obj


def visible_exercise(eid):
    ex = db.session.get(Exercise, eid)
    if ex is None or (ex.user_id not in (None, current_user.id)):
        abort(404)
    return ex


def safe_next(target):
    if target and target.startswith("/") and not target.startswith("//") and not urlparse(target).netloc:
        return target
    return None


bp.add_app_template_global(BM.REGIONS, "REGIONS")


@bp.app_template_global("ex_visual")
def ex_visual(e):
    """Thumbnail for server-rendered pages: photo, else animated illustration (still + animated url), else body map."""
    photo = ex_img(e)
    if photo:
        return dict(src=photo, anim="", photo=True)
    if e.art and FG.has(e.art):
        return dict(src=url_for("main.exercise_art", key=e.art), anim=url_for("main.exercise_art", key=e.art, a=1), photo=False)
    main = BM.parse(e.main_muscles) or BM.defaults(e.muscle_group)
    return dict(src=url_for("main.muscle_map", p=",".join(main), v=BM.choose_view(main), c="auto"), anim="", photo=False)


@bp.app_template_filter("extract")
def f_extract(key, mapping):
    return mapping.get(key, key)


@bp.app_template_global("ex_img")
def ex_img(e):
    return url_for("static", filename="uploads/exercises/" + e.image) if e.image else None


@bp.app_template_filter("dw")
def f_dw(v):
    return "–" if v is None else fmt(S.to_disp_w(v, units()))

@bp.app_template_filter("dl")
def f_dl(v):
    return "–" if v is None else fmt(S.to_disp_l(v, units()))

@bp.app_template_filter("vol")
def f_vol(v):
    return "{:,.0f}".format(S.to_disp_w(v or 0, units()))

@bp.app_template_filter("num")
def f_num(v):
    return fmt(v)


@bp.app_context_processor
def ctx():
    if current_user.is_authenticated:
        p = current_user.profile
        return dict(theme=p.theme, wl="lb" if p.units == "imperial" else "kg", ll="in" if p.units == "imperial" else "cm", profile=p,
                    ai_enabled=bool(current_app.config.get("ANTHROPIC_API_KEY")))
    return dict(theme="dark", wl="kg", ll="cm", profile=None, ai_enabled=False)


@bp.before_request
def need_onboarding():
    if current_user.is_authenticated and not current_user.profile.onboarded:
        if request.endpoint not in ("main.onboarding", "main.logout", "static", "main.theme", "main.manifest", "main.service_worker"):
            return redirect(url_for("main.onboarding"))


@bp.before_request
def touch_last_seen():
    u = current_user
    if u.is_authenticated and request.endpoint != "static":
        now = datetime.utcnow()
        if u.last_seen_at is None or now - u.last_seen_at > timedelta(hours=1):
            u.last_seen_at = now
            db.session.commit()


@bp.after_request
def no_cache(resp):
    if current_user.is_authenticated and request.endpoint not in ("static", "main.muscle_map", "main.exercise_art"):
        resp.headers["Cache-Control"] = "no-store"
    return resp


# ---------- installable app (Android "Add to Home screen") ----------
@bp.route("/manifest.webmanifest")
def manifest():
    icon = lambda f, s, p="any": {"src": url_for("static", filename="icons/" + f), "sizes": s, "type": "image/png", "purpose": p}
    data = {"name": "Setwise", "short_name": "Setwise", "description": "Gym and fitness tracker", "start_url": "/dashboard",
            "scope": "/", "display": "standalone", "background_color": "#0d1117", "theme_color": "#0d1117",
            "icons": [icon("icon-192.png", "192x192"), icon("icon-512.png", "512x512"), icon("icon-maskable-512.png", "512x512", "maskable")]}
    return Response(__import__("json").dumps(data), mimetype="application/manifest+json")


@bp.route("/sw.js")
def service_worker():
    resp = current_app.send_static_file("sw.js")
    resp.headers["Service-Worker-Allowed"] = "/"
    resp.headers["Cache-Control"] = "no-cache"
    return resp


# ---------- auth ----------
@bp.route("/")
def index():
    if current_user.is_authenticated:
        return redirect(url_for("main.dashboard"))
    return render_template("landing.html")


@bp.route("/register", methods=["GET", "POST"])
def register():
    if current_user.is_authenticated:
        return redirect(url_for("main.dashboard"))
    form = RegisterForm()
    if form.validate_on_submit():
        u = User(username=form.username.data.strip(), email=form.email.data.strip().lower())
        u.set_password(form.password.data)
        u.profile = Profile(display_name=u.username)
        db.session.add(u)
        db.session.commit()
        login_user(u)
        return redirect(url_for("main.onboarding"))
    return render_template("auth.html", form=form, mode="register")


@bp.route("/login", methods=["GET", "POST"])
def login():
    if current_user.is_authenticated:
        return redirect(url_for("main.dashboard"))
    form = LoginForm()
    if form.validate_on_submit():
        ident = form.identifier.data.strip()
        u = User.query.filter(or_(User.username.ilike(ident), User.email == ident.lower())).first()
        if u and u.check_password(form.password.data):
            login_user(u, remember=True)
            u.last_login_at = datetime.utcnow()
            db.session.commit()
            return redirect(safe_next(request.args.get("next")) or url_for("main.dashboard"))
        flash("Wrong username/email or password.", "error")
    return render_template("auth.html", form=form, mode="login")


@bp.route("/logout", methods=["POST"])
@login_required
def logout():
    logout_user()
    return redirect(url_for("main.index"))


@bp.route("/theme", methods=["POST"])
@login_required
def theme():
    p = current_user.profile
    p.theme = "light" if p.theme == "dark" else "dark"
    db.session.commit()
    return redirect(safe_next(request.form.get("next")) or url_for("main.dashboard"))


@bp.route("/onboarding", methods=["GET", "POST"])
@login_required
def onboarding():
    p = current_user.profile
    if request.method == "POST":
        u = request.form.get("units") if request.form.get("units") in ("metric", "imperial") else "metric"
        name = request.form.get("display_name", "").strip()[:60]
        if not name:
            flash("Add a display name.", "error")
            return render_template("onboarding.html")
        p.display_name, p.units = name, u
        p.experience = request.form.get("experience") if request.form.get("experience") in ("Beginner", "Intermediate", "Advanced") else None
        p.goal_text = request.form.get("goal_text", "")[:60] or None
        age = fnum(request.form.get("age"), 10, 100)
        p.age = int(age) if age else None
        h = fnum(request.form.get("height"), 50, 280)
        p.height_cm = S.to_cm(h, u) if h else None
        wt = fnum(request.form.get("weekly_target"), 1, 7)
        p.weekly_target = int(wt) if wt else 3
        bw = fnum(request.form.get("weight"), 20, 700)
        if bw:
            db.session.add(Measurement(user_id=current_user.id, date=date.today(), weight_kg=S.to_kg(bw, u)))
        p.onboarded = True
        db.session.commit()
        flash("You're set. Log your first workout when you're ready.", "ok")
        return redirect(url_for("main.dashboard"))
    return render_template("onboarding.html")


# ---------- dashboard ----------
@bp.route("/dashboard")
@login_required
def dashboard():
    uid, u, today = current_user.id, units(), date.today()
    rows = S.set_rows(uid)
    dates = S.workout_dates(uid)
    cur_streak, longest = S.streaks(dates)
    best, events = S.personal_records(rows)
    total_workouts = Workout.query.filter_by(user_id=uid).count()
    wk = S.monday(today)
    week_count = sum(1 for d in dates if d >= wk)
    counts = {}
    for d in dates:
        counts[d] = counts.get(d, 0) + 1
    start = wk - timedelta(days=77)
    grid = [[dict(d=start + timedelta(days=7 * w + i), n=counts.get(start + timedelta(days=7 * w + i), 0),
                  future=start + timedelta(days=7 * w + i) > today) for i in range(7)] for w in range(12)]
    weekly_vol = []
    for i in range(7, -1, -1):
        a = wk - timedelta(days=7 * i)
        v = sum(r["reps"] * r["w"] for r in rows if a <= r["date"] < a + timedelta(days=7))
        weekly_vol.append((a.strftime("%b %d"), round(S.to_disp_w(v, u))))
    m30 = {}
    for r in rows:
        if r["date"] > today - timedelta(days=30):
            m30[r["group"]] = m30.get(r["group"], 0) + 1
    latest_w = Measurement.query.filter(Measurement.user_id == uid, Measurement.weight_kg.isnot(None)).order_by(Measurement.date.desc()).first()
    S.refresh_goals(current_user)
    goals = [(g, S.goal_progress(g, uid)) for g in current_user.goals if not g.achieved_at][:3]
    recent = Workout.query.filter_by(user_id=uid).order_by(Workout.date.desc(), Workout.id.desc()).limit(5).all()
    top_prs = sorted(best.values(), key=lambda b: b["date"], reverse=True)[:5]
    month_start = today.replace(day=1)
    return render_template(
        "dashboard.html", total_workouts=total_workouts, week_count=week_count, streak=cur_streak, longest=longest,
        total_volume=sum(r["reps"] * r["w"] for r in rows), latest_weight=latest_w, grid=grid, weekly_vol=weekly_vol,
        muscle30=sorted(m30.items(), key=lambda kv: -kv[1]), prs=top_prs, goals=goals, recent=recent,
        totals=S.workout_totals, tips=S.insights(uid, u),
        month_workouts=sum(1 for d in dates if d >= month_start),
        month_volume=sum(r["reps"] * r["w"] for r in rows if r["date"] >= month_start),
        ring=min(1.0, week_count / max(1, current_user.profile.weekly_target)))


# ---------- workouts ----------
def favorite_ids():
    return {f.exercise_id for f in ExerciseFavorite.query.filter_by(user_id=current_user.id)}


def exercise_json(e, favs):
    main = BM.parse(e.main_muscles) or BM.defaults(e.muscle_group)
    other = [r for r in BM.parse(e.other_muscles) if r not in main]
    view = BM.choose_view(main)
    mp = lambda v, c="full": url_for("main.muscle_map", p=",".join(main), s=",".join(other), v=v, c=c)
    photo = ex_img(e)
    art = e.art if (e.art and FG.has(e.art)) else None
    art_url = url_for("main.exercise_art", key=art) if art else None
    art_anim = url_for("main.exercise_art", key=art, a=1) if art else None
    return dict(id=e.id, art=art_url, art_anim=art_anim, art_similar=e.user_id is not None, name=e.name, group=e.muscle_group, muscle=e.muscle_group, equipment=e.equipment or "", difficulty=e.difficulty,
                main=main, other=other, summary=e.summary or "", steps=e.instructions or "", tips=[t for t in (e.tips or "").splitlines() if t.strip()],
                link=e.link_url, photo=photo, image=photo, thumb=photo or art_url or mp(view, "auto"), map_front=mp("front"), map_back=mp("back"),
                custom=e.user_id is not None, mine=e.user_id == current_user.id, fav=e.id in favs)


def exercise_payload():
    favs = favorite_ids()
    exs = Exercise.query.filter(or_(Exercise.user_id.is_(None), Exercise.user_id == current_user.id)).order_by(Exercise.name).all()
    return [exercise_json(e, favs) for e in exs]


def art_options():
    from .seed_data import EXERCISES
    out = {}
    for n, g, _eq, _i in sorted(EXERCISES):
        if FG.has(FG.slug(n)):
            out.setdefault(g, []).append((FG.slug(n), n))
    return [(g, out[g]) for g in S.GROUPS if g in out]


def form_ctx(ex):
    return dict(art_options=art_options(), sel_art=ex.art, regions=BM.REGIONS, sel_main=BM.parse(ex.main_muscles), sel_other=BM.parse(ex.other_muscles), groups=S.GROUPS,
                difficulties=("Beginner", "Intermediate", "Advanced"))


@bp.route("/exercise-art/<key>.svg")
def exercise_art(key):
    """Animated (a=1) or still illustration for a built-in exercise. Pure function of the key, so cached."""
    if not FG.has(key):
        abort(404)
    return Response(FG.render_spec(key, request.args.get("a") == "1"), mimetype="image/svg+xml", headers={"Cache-Control": "public, max-age=86400"})


@bp.route("/muscle-map.svg")
def muscle_map():
    """Body diagram for any combination of muscles. Pure function of the query string, so it is cached hard."""
    p, sec = BM.parse(request.args.get("p")), BM.parse(request.args.get("s"))
    view = "back" if request.args.get("v") == "back" else "front"
    svg = BM.render(p, sec, view, "auto" if request.args.get("c") == "auto" else "full")
    return Response(svg, mimetype="image/svg+xml", headers={"Cache-Control": "public, max-age=86400"})


def recent_exercise_ids(uid, n=10):
    rows = (db.session.query(WorkoutExercise.exercise_id).join(Workout, Workout.id == WorkoutExercise.workout_id)
            .filter(Workout.user_id == uid).order_by(Workout.date.desc(), WorkoutExercise.id.desc()).limit(80).all())
    out = []
    for (i,) in rows:
        if i not in out:
            out.append(i)
    return out[:n]


def last_sets(uid, u):
    """Most recent logged sets per exercise, in display units, for the 'last time' hint."""
    out = {}
    for r in S.set_rows(uid):
        e = out.setdefault(r["ex_id"], dict(wid=r["wid"], sets=[]))
        if e["wid"] != r["wid"]:
            e = out[r["ex_id"]] = dict(wid=r["wid"], sets=[])
        e["sets"].append("%s×%d" % (fmt(S.to_disp_w(r["w"], u)), r["reps"]))
    return {k: ", ".join(v["sets"][:6]) for k, v in out.items()}


def serialize(w, blank_date=False):
    u = units()
    return dict(
        name=w.name, date=date.today().isoformat() if blank_date else w.date.isoformat(),
        duration=None if blank_date else w.duration_min, notes="" if blank_date else (w.notes or ""),
        exercises=[dict(exercise_id=we.exercise_id, name=we.exercise.name, muscle=we.exercise.muscle_group, notes=we.notes or "",
                        sets=[dict(reps=s.reps, weight=round(S.to_disp_w(s.weight_kg, u), 1), rest=s.rest_sec) for s in we.sets])
                   for we in w.exercises])


@bp.route("/workouts")
@login_required
def workouts():
    q = Workout.query.filter_by(user_id=current_user.id)
    if request.args.get("q"):
        q = q.filter(Workout.name.ilike("%" + request.args["q"].strip() + "%"))
    page = max(1, int(request.args.get("page", 1) if request.args.get("page", "1").isdigit() else 1))
    pg = q.order_by(Workout.date.desc(), Workout.id.desc()).paginate(page=page, per_page=15, error_out=False)
    return render_template("workouts.html", pg=pg, totals=S.workout_totals)


@bp.route("/workouts/new")
@login_required
def workout_new():
    src, data = None, dict(name="", date=date.today().isoformat(), duration=None, notes="", exercises=[])
    if request.args.get("from", "").isdigit():
        src = owned(Workout, int(request.args["from"]))
        data = serialize(src, blank_date=True)
    if request.args.get("ex", "").isdigit():
        pre = visible_exercise(int(request.args["ex"]))
        data["exercises"] = [dict(exercise_id=pre.id, name=pre.name, muscle=pre.muscle_group, notes="", sets=[dict(reps="", weight="", rest="")])]
    tpl = Workout.query.filter_by(user_id=current_user.id, is_template=True).order_by(Workout.name).all()
    last = Workout.query.filter_by(user_id=current_user.id).order_by(Workout.date.desc(), Workout.id.desc()).first()
    return render_template("workout_edit.html", w=None, data=data, templates=tpl, last=last, src=src,
                           exercises=exercise_payload(), lasts=last_sets(current_user.id, units()), recent=recent_exercise_ids(current_user.id), wid=None)


@bp.route("/workouts/<int:wid>")
@login_required
def workout_view(wid):
    w = owned(Workout, wid)
    best, _ = S.personal_records([r for r in S.set_rows(current_user.id) if r["date"] <= w.date])
    return render_template("workout_view.html", w=w, t=S.workout_totals(w), best=best)


@bp.route("/workouts/<int:wid>/edit")
@login_required
def workout_edit(wid):
    w = owned(Workout, wid)
    return render_template("workout_edit.html", w=w, data=serialize(w), templates=[], last=None, src=None,
                           exercises=exercise_payload(), lasts=last_sets(current_user.id, units()), recent=recent_exercise_ids(current_user.id), wid=wid)


def apply_workout(w, d):
    u = units()
    name = str(d.get("name", "")).strip()[:80]
    if not name:
        return "Give the workout a name."
    try:
        day = date.fromisoformat(str(d.get("date")))
    except ValueError:
        return "Choose a valid date."
    if day > date.today() + timedelta(days=1):
        return "Workout dates can't be in the future."
    dur = d.get("duration")
    dur = None if dur in (None, "") else fnum(dur, 0, 1440)
    exs = d.get("exercises")
    if not isinstance(exs, list) or not exs or len(exs) > 40:
        return "Add at least one exercise."
    clean = []
    for i, e in enumerate(exs):
        try:
            ex = visible_exercise(int(e.get("exercise_id")))
        except (TypeError, ValueError):
            return "Invalid exercise."
        sets = []
        for s in (e.get("sets") or [])[:30]:
            reps, wt = fnum(s.get("reps"), 1, 10000), fnum(s.get("weight") or 0, 0, 5000)
            if reps is None or wt is None:
                continue
            rest = fnum(s.get("rest"), 0, 3600) if s.get("rest") not in (None, "") else None
            sets.append((int(reps), S.to_kg(wt, u), int(rest) if rest is not None else None))
        if not sets:
            return "%s needs at least one set with reps." % ex.name
        clean.append((ex, str(e.get("notes", ""))[:300], sets))
    w.name, w.date, w.duration_min, w.notes = name, day, int(dur) if dur is not None else None, str(d.get("notes", ""))[:2000]
    w.exercises.clear()
    db.session.flush()
    for pos, (ex, note, sets) in enumerate(clean):
        we = WorkoutExercise(exercise_id=ex.id, position=pos, notes=note or None)
        for n, (r, kg, rest) in enumerate(sets, 1):
            we.sets.append(SetEntry(set_no=n, reps=r, weight_kg=kg, rest_sec=rest))
        w.exercises.append(we)
    return None


@bp.route("/api/workouts", methods=["POST"])
@bp.route("/api/workouts/<int:wid>", methods=["PUT"])
@login_required
def api_save_workout(wid=None):
    d = request.get_json(silent=True)
    if not isinstance(d, dict):
        return jsonify(error="Invalid request."), 400
    w = owned(Workout, wid) if wid else Workout(user_id=current_user.id)
    with db.session.no_autoflush:
        err = apply_workout(w, d)
    if err:
        db.session.rollback()
        return jsonify(error=err), 400
    if not wid:
        db.session.add(w)
    db.session.commit()
    for a in S.check_achievements(current_user):
        flash("%s|%s|%s" % (a.icon, a.name, a.description), "achievement")
    flash("Workout saved.", "ok")
    return jsonify(redirect=url_for("main.workout_view", wid=w.id))


@bp.route("/workouts/<int:wid>/delete", methods=["POST"])
@login_required
def workout_delete(wid):
    db.session.delete(owned(Workout, wid))
    db.session.commit()
    flash("Workout deleted.", "ok")
    return redirect(url_for("main.workouts"))


@bp.route("/workouts/<int:wid>/template", methods=["POST"])
@login_required
def workout_template(wid):
    w = owned(Workout, wid)
    w.is_template = not w.is_template
    db.session.commit()
    flash("Saved as a template." if w.is_template else "Removed from templates.", "ok")
    return redirect(url_for("main.workout_view", wid=wid))


@bp.route("/calendar")
@login_required
def calendar_view():
    try:
        y, m = [int(x) for x in request.args.get("m", "").split("-")]
        first = date(y, m, 1)
    except ValueError:
        first = date.today().replace(day=1)
    nxt = (first + timedelta(days=32)).replace(day=1)
    prv = (first - timedelta(days=1)).replace(day=1)
    ws = Workout.query.filter(Workout.user_id == current_user.id, Workout.date >= first - timedelta(days=7),
                              Workout.date < nxt + timedelta(days=7)).order_by(Workout.id).all()
    by = {}
    for w in ws:
        by.setdefault(w.date, []).append(w)
    weeks = cal.Calendar(0).monthdatescalendar(first.year, first.month)
    return render_template("calendar.html", weeks=weeks, by=by, first=first, nxt=nxt, prv=prv, today=date.today())


# ---------- exercises ----------
@bp.route("/exercises")
@login_required
def exercises():
    g = request.args.get("group", "")
    return render_template("exercises.html", data=exercise_payload(), regions=BM.REGIONS, groups=S.GROUPS,
                           init=dict(q=request.args.get("q", "").strip()[:60], group=g if g in S.GROUPS else "", mine=bool(request.args.get("mine"))),
                           front=BM.render([], [], "front", interactive=True), back=BM.render([], [], "back", interactive=True))


@bp.route("/api/exercises/<int:eid>/favorite", methods=["POST"])
@login_required
def exercise_favorite(eid):
    visible_exercise(eid)
    f = ExerciseFavorite.query.filter_by(user_id=current_user.id, exercise_id=eid).first()
    if f:
        db.session.delete(f)
    else:
        db.session.add(ExerciseFavorite(user_id=current_user.id, exercise_id=eid))
    db.session.commit()
    return jsonify(fav=f is None)


@bp.route("/exercises/new", methods=["GET", "POST"])
@login_required
def exercise_new():
    ex = Exercise(user_id=current_user.id, muscle_group="Chest")
    if request.method == "GET":
        return render_template("exercise_form.html", ex=ex, action=url_for("main.exercise_new"), back=url_for("main.exercises"), admin=False, creating=True, **form_ctx(ex))
    err = M.apply_form(ex, request.form, request.files, current_user.id)
    if err:
        flash(err, "error")
        return redirect(url_for("main.exercise_new"))
    db.session.add(ex)
    db.session.commit()
    flash("%s added to your library." % ex.name, "ok")
    return redirect(url_for("main.exercises", mine=1))


@bp.route("/exercises/<int:eid>/edit", methods=["GET", "POST"])
@login_required
def exercise_edit(eid):
    ex = visible_exercise(eid)
    if ex.user_id != current_user.id:
        abort(403)
    if request.method == "POST":
        err = M.apply_form(ex, request.form, request.files, current_user.id)
        if err:
            flash(err, "error")
            db.session.rollback()
        else:
            db.session.commit()
            flash("Exercise updated.", "ok")
            return redirect(url_for("main.exercise_detail", eid=ex.id))
    return render_template("exercise_form.html", ex=ex, action=url_for("main.exercise_edit", eid=ex.id),
                           back=url_for("main.exercise_detail", eid=ex.id), admin=False, creating=False, **form_ctx(ex))


@bp.route("/exercises/<int:eid>")
@login_required
def exercise_detail(eid):
    ex = visible_exercise(eid)
    rows = [r for r in S.set_rows(current_user.id) if r["ex_id"] == eid]
    sessions = {}
    for r in rows:
        sessions.setdefault((r["date"], r["wid"]), []).append(r)
    best, _ = S.personal_records(rows)
    return render_template("exercise_detail.html", ex=ex, x=exercise_json(ex, favorite_ids()), regions=BM.REGIONS,
                           sessions=sorted(sessions.items(), reverse=True), best=best.get(eid))


@bp.route("/exercises/<int:eid>/delete", methods=["POST"])
@login_required
def exercise_delete(eid):
    ex = visible_exercise(eid)
    if ex.user_id != current_user.id:
        abort(403)
    if WorkoutExercise.query.filter_by(exercise_id=eid).first() or Goal.query.filter_by(exercise_id=eid).first():
        flash("%s is used in your workouts or goals, so it can't be deleted." % ex.name, "error")
        return redirect(url_for("main.exercises", mine=1))
    img = ex.image
    ExerciseFavorite.query.filter_by(exercise_id=eid).delete()
    db.session.delete(ex)
    db.session.commit()
    M.delete_image(img)
    flash("Exercise deleted.", "ok")
    return redirect(url_for("main.exercises", mine=1))


# ---------- progress ----------
@bp.route("/progress")
@login_required
def progress():
    return render_template("progress.html", ranges=RANGE_LABELS)


@bp.route("/api/progress")
@login_required
def api_progress():
    days = RANGES.get(request.args.get("range", "30"), 30)
    ex = int(request.args["exercise"]) if request.args.get("exercise", "").isdigit() else None
    data = S.progress_data(current_user.id, days, ex, units())
    if ex is None and data["exercises"]:
        data = S.progress_data(current_user.id, days, data["exercises"][0]["id"], units())
        data["selected"] = data["exercises"][0]["id"]
    else:
        data["selected"] = ex
    return jsonify(data)


# ---------- measurements ----------
@bp.route("/measurements", methods=["GET", "POST"])
@login_required
def measurements():
    u = units()
    if request.method == "POST":
        try:
            day = date.fromisoformat(request.form.get("date", ""))
        except ValueError:
            day = None
        vals, bad = {}, False
        for col, label, kind in MEASURES:
            raw = request.form.get(col, "").strip()
            if not raw:
                continue
            lo, hi = {"w": (20, 700), "l": (10, 400), "%": (2, 70)}[kind]
            v = fnum(raw, lo, hi)
            if v is None:
                flash("%s must be between %d and %d." % (label, lo, hi), "error")
                bad = True
            else:
                vals[col] = S.to_kg(v, u) if kind == "w" else (S.to_cm(v, u) if kind == "l" else v)
        if day is None or day > date.today():
            flash("Choose a date that isn't in the future.", "error")
        elif not vals and not bad:
            flash("Enter at least one measurement.", "error")
        elif not bad:
            db.session.add(Measurement(user_id=current_user.id, date=day, **vals))
            db.session.commit()
            for a in S.check_achievements(current_user):
                flash("%s|%s|%s" % (a.icon, a.name, a.description), "achievement")
            flash("Measurements saved.", "ok")
            return redirect(url_for("main.measurements"))
    ms = Measurement.query.filter_by(user_id=current_user.id).order_by(Measurement.date).all()
    series = {}
    for col, label, kind in MEASURES:
        pts = [(m.date.isoformat(), getattr(m, col)) for m in ms if getattr(m, col) is not None]
        conv = (lambda v: round(S.to_disp_w(v, u), 1)) if kind == "w" else ((lambda v: round(S.to_disp_l(v, u), 1)) if kind == "l" else (lambda v: v))
        if pts:
            series[col] = dict(label=label, labels=[p[0] for p in pts], data=[conv(p[1]) for p in pts])
    return render_template("measurements.html", ms=list(reversed(ms)), series=series, measures=MEASURES, today=date.today())


@bp.route("/measurements/<int:mid>/delete", methods=["POST"])
@login_required
def measurement_delete(mid):
    db.session.delete(owned(Measurement, mid))
    db.session.commit()
    flash("Entry deleted.", "ok")
    return redirect(url_for("main.measurements"))


# ---------- goals & achievements ----------
@bp.route("/goals", methods=["GET", "POST"])
@login_required
def goals():
    u = units()
    if request.method == "POST":
        kind = request.form.get("kind")
        t = fnum(request.form.get("target"), 0.1, 100000)
        ex_id = None
        if kind not in ("weight", "lift", "workouts", "weekly", "streak") or t is None:
            flash("Choose a goal type and a target.", "error")
            return redirect(url_for("main.goals"))
        if kind == "lift":
            ex_id = visible_exercise(int(request.form.get("exercise_id") or 0)).id if (request.form.get("exercise_id") or "").isdigit() else None
            if ex_id is None:
                flash("Pick an exercise for a lift goal.", "error")
                return redirect(url_for("main.goals"))
        if kind in ("weight", "lift"):
            t = S.to_kg(t, u)
        elif kind == "weekly" and t > 7:
            flash("A weekly target can't be more than 7.", "error")
            return redirect(url_for("main.goals"))
        db.session.add(Goal(user_id=current_user.id, kind=kind, target=t, exercise_id=ex_id))
        db.session.commit()
        S.refresh_goals(current_user)
        flash("Goal added.", "ok")
        return redirect(url_for("main.goals"))
    S.refresh_goals(current_user)
    items = [(g, S.goal_progress(g, current_user.id)) for g in sorted(current_user.goals, key=lambda g: (g.achieved_at is not None, -g.id))]
    return render_template("goals.html", items=items, exercises=exercise_payload())


@bp.route("/goals/<int:gid>/delete", methods=["POST"])
@login_required
def goal_delete(gid):
    db.session.delete(owned(Goal, gid))
    db.session.commit()
    flash("Goal removed.", "ok")
    return redirect(url_for("main.goals"))


@bp.route("/achievements")
@login_required
def achievements():
    earned = {ua.achievement_id: ua.earned_at for ua in current_user.earned}
    return render_template("achievements.html", items=Achievement.query.order_by(Achievement.id).all(), earned=earned)


# ---------- profile ----------
@bp.route("/profile", methods=["GET", "POST"])
@login_required
def profile_page():
    p, pw = current_user.profile, PasswordForm(prefix="pw")
    if request.method == "POST" and request.form.get("form") == "password":
        if pw.validate_on_submit():
            if current_user.check_password(pw.current.data):
                current_user.set_password(pw.new.data)
                db.session.commit()
                flash("Password changed.", "ok")
                return redirect(url_for("main.profile_page"))
            pw.current.errors.append("That isn't your current password.")
    elif request.method == "POST":
        newu = request.form.get("units") if request.form.get("units") in ("metric", "imperial") else p.units
        name = request.form.get("display_name", "").strip()[:60]
        if not name:
            flash("Display name can't be empty.", "error")
            return redirect(url_for("main.profile_page"))
        h = fnum(request.form.get("height"), 50, 280)
        age = fnum(request.form.get("age"), 10, 100)
        wt = fnum(request.form.get("weekly_target"), 1, 7)
        p.display_name, p.units = name, newu
        p.height_cm = S.to_cm(h, newu) if h else None
        p.age = int(age) if age else None
        p.weekly_target = int(wt) if wt else p.weekly_target
        p.experience = request.form.get("experience") if request.form.get("experience") in ("Beginner", "Intermediate", "Advanced") else None
        p.goal_text = request.form.get("goal_text", "").strip()[:60] or None
        f = request.files.get("avatar")
        if f and f.filename:
            ext = os.path.splitext(f.filename)[1].lower()
            head = f.stream.read(12)
            f.stream.seek(0)
            magic = head.startswith(b"\x89PNG") or head.startswith(b"\xff\xd8\xff") or (head[:4] == b"RIFF" and head[8:12] == b"WEBP")
            if ext not in (".png", ".jpg", ".jpeg", ".webp") or not magic:
                flash("Profile picture must be a PNG, JPG or WebP image.", "error")
                return redirect(url_for("main.profile_page"))
            fn = "%d_%s%s" % (current_user.id, uuid.uuid4().hex[:10], ext)
            f.save(os.path.join(current_app.static_folder, "uploads", fn))
            if p.avatar:
                try: os.remove(os.path.join(current_app.static_folder, "uploads", p.avatar))
                except OSError: pass
            p.avatar = fn
        db.session.commit()
        flash("Profile saved.", "ok")
        return redirect(url_for("main.profile_page"))
    return render_template("profile.html", pw=pw)


@bp.route("/export/<kind>.csv")
@login_required
def export(kind):
    out, w = io.StringIO(), None
    out_w = csv.writer(out)
    u = units()
    wl = "lb" if u == "imperial" else "kg"
    if kind == "workouts":
        out_w.writerow(["date", "workout", "duration_min", "exercise", "muscle_group", "set", "reps", "weight_" + wl, "rest_sec"])
        for wk in Workout.query.filter_by(user_id=current_user.id).order_by(Workout.date, Workout.id):
            for we in wk.exercises:
                for s in we.sets:
                    out_w.writerow([wk.date, wk.name, wk.duration_min, we.exercise.name, we.exercise.muscle_group, s.set_no,
                                    s.reps, fmt(S.to_disp_w(s.weight_kg, u)), s.rest_sec])
    elif kind == "measurements":
        ll = "in" if u == "imperial" else "cm"
        out_w.writerow(["date", "weight_" + wl] + [c[0].replace("_cm", "_" + ll) for c in MEASURES[1:7]] + ["body_fat_pct"])
        for m in Measurement.query.filter_by(user_id=current_user.id).order_by(Measurement.date):
            row = [m.date, None if m.weight_kg is None else fmt(S.to_disp_w(m.weight_kg, u))]
            row += [None if getattr(m, c[0]) is None else fmt(S.to_disp_l(getattr(m, c[0]), u)) for c in MEASURES[1:7]]
            out_w.writerow(row + [m.body_fat])
    else:
        abort(404)
    return Response(out.getvalue(), mimetype="text/csv", headers={"Content-Disposition": "attachment; filename=setwise-%s.csv" % kind})
