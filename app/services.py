"""Analytics and rules. All numbers come from the user's saved sets; nothing is invented."""
from collections import OrderedDict, defaultdict
from datetime import date, datetime, timedelta
from . import db
from .models import (Workout, WorkoutExercise, SetEntry, Exercise, Measurement, Goal,
                     Achievement, UserAchievement)

KG_LB = 2.2046226218
CM_IN = 2.54
GROUPS = ["Chest", "Back", "Shoulders", "Biceps", "Triceps", "Legs", "Glutes", "Abs", "Calves", "Full body"]


def monday(d):
    return d - timedelta(days=d.weekday())

def to_kg(v, u): return v / KG_LB if u == "imperial" else v
def to_disp_w(kg, u): return kg * KG_LB if u == "imperial" else kg
def to_cm(v, u): return v * CM_IN if u == "imperial" else v
def to_disp_l(cm, u): return cm / CM_IN if u == "imperial" else cm
def e1rm(w, r): return w * (1 + r / 30.0)


def set_rows(uid):
    q = (db.session.query(Workout.id, Workout.date, Exercise.id, Exercise.name, Exercise.muscle_group,
                          SetEntry.reps, SetEntry.weight_kg)
         .join(WorkoutExercise, WorkoutExercise.workout_id == Workout.id)
         .join(Exercise, Exercise.id == WorkoutExercise.exercise_id)
         .join(SetEntry, SetEntry.workout_exercise_id == WorkoutExercise.id)
         .filter(Workout.user_id == uid)
         .order_by(Workout.date, Workout.id, WorkoutExercise.position, SetEntry.set_no))
    return [dict(wid=a, date=b, ex_id=c, ex=d, group=e, reps=f, w=g) for a, b, c, d, e, f, g in q]


def workout_dates(uid):
    return [r[0] for r in db.session.query(Workout.date).filter_by(user_id=uid).distinct()]


def workout_totals(w):
    sets = [s for we in w.exercises for s in we.sets]
    return dict(sets=len(sets), reps=sum(s.reps for s in sets), volume=sum(s.reps * s.weight_kg for s in sets))


def streaks(dates):
    ds = sorted(set(dates))
    longest = run = 0
    prev = None
    for d in ds:
        run = run + 1 if prev and (d - prev).days == 1 else 1
        longest = max(longest, run)
        prev = d
    s = set(ds)
    today = date.today()
    d = today if today in s else today - timedelta(days=1)
    cur = 0
    while d in s:
        cur += 1
        d -= timedelta(days=1)
    return cur, longest


def personal_records(rows):
    """Returns (best per exercise, PR events). A PR beats a heavier weight set in an EARLIER workout."""
    best, events, sessions = {}, [], OrderedDict()
    for r in rows:
        sessions.setdefault((r["wid"], r["ex_id"]), []).append(r)
    for (wid, ex_id), rs in sessions.items():
        top = max(rs, key=lambda r: (r["w"], r["reps"]))
        if top["w"] <= 0:
            continue
        prior = best.get(ex_id)
        if prior is not None and top["w"] > prior["w"]:
            events.append(dict(date=top["date"], ex=top["ex"], ex_id=ex_id, w=top["w"], reps=top["reps"],
                               prev=prior["w"], wid=wid))
        if prior is None or top["w"] > prior["w"]:
            best[ex_id] = dict(w=top["w"], reps=top["reps"], date=top["date"], ex=top["ex"], wid=wid)
    return best, events


def consistent_weeks(dates, per_week=3, run_len=4):
    counts = defaultdict(int)
    for d in dates:
        counts[monday(d)] += 1
    run, prev = 0, None
    for wk in sorted(k for k, v in counts.items() if v >= per_week):
        run = run + 1 if prev and (wk - prev).days == 7 else 1
        if run >= run_len:
            return True
        prev = wk
    return False


def goal_progress(g, uid):
    cur, pct = None, 0.0
    if g.kind == "weight":
        ms = Measurement.query.filter(Measurement.user_id == uid, Measurement.weight_kg.isnot(None)).order_by(Measurement.date).all()
        if ms:
            start, cur = ms[0].weight_kg, ms[-1].weight_kg
            pct = 100.0 if start == g.target else (start - cur) / (start - g.target) * 100
            if abs(cur - g.target) < 0.05: pct = 100.0
    elif g.kind == "lift":
        best, _ = personal_records(set_rows(uid))
        cur = best.get(g.exercise_id, {}).get("w", 0)
        pct = cur / g.target * 100 if g.target else 0
    elif g.kind == "workouts":
        cur = Workout.query.filter_by(user_id=uid).count()
        pct = cur / g.target * 100
    elif g.kind == "weekly":
        cur = Workout.query.filter(Workout.user_id == uid, Workout.date >= monday(date.today())).count()
        pct = cur / g.target * 100
    elif g.kind == "streak":
        cur = streaks(workout_dates(uid))[0]
        pct = cur / g.target * 100
    return dict(current=cur, pct=max(0.0, min(100.0, pct)))


def refresh_goals(user):
    now = datetime.utcnow()
    for g in user.goals:
        if g.achieved_at is None and goal_progress(g, user.id)["pct"] >= 100:
            g.achieved_at = now
    db.session.commit()


def check_achievements(user):
    """Award any newly earned achievements; returns the list of new Achievement rows."""
    uid = user.id
    refresh_goals(user)
    rows = set_rows(uid)
    dates = workout_dates(uid)
    n = Workout.query.filter_by(user_id=uid).count()
    _, events = personal_records(rows)
    ok = {
        "first_workout": n >= 1, "w10": n >= 10, "w50": n >= 50, "first_pr": bool(events),
        "streak7": streaks(dates)[1] >= 7, "consistency": consistent_weeks(dates),
        "vol10k": sum(r["reps"] * r["w"] for r in rows) >= 10000,
        "goal_getter": any(g.achieved_at for g in user.goals),
    }
    have = {ua.achievement.code for ua in user.earned}
    new = []
    for a in Achievement.query:
        if ok.get(a.code) and a.code not in have:
            db.session.add(UserAchievement(user_id=uid, achievement_id=a.id))
            new.append(a)
    db.session.commit()
    return new


def bucket_key(d, weekly):
    return monday(d) if weekly else d


def progress_data(uid, days, ex_id, units):
    today = date.today()
    rows = set_rows(uid)
    since = today - timedelta(days=days - 1) if days else None
    cur = [r for r in rows if since is None or r["date"] >= since]
    prev = []
    if since:
        ps = since - timedelta(days=days)
        prev = [r for r in rows if ps <= r["date"] < since]
    weekly = (days == 0 and cur and (today - cur[0]["date"]).days > 90) or days > 90

    def totals(rs):
        wids = {r["wid"] for r in rs}
        vol = sum(r["reps"] * r["w"] for r in rs)
        return dict(workouts=len(wids), sets=len(rs), volume=to_disp_w(vol, units),
                    per_workout=to_disp_w(vol / len(wids), units) if wids else 0)

    vol = OrderedDict()
    for r in cur:
        k = bucket_key(r["date"], weekly)
        vol[k] = vol.get(k, 0) + r["reps"] * r["w"]
    freq = OrderedDict()
    seen = set()
    for r in cur:
        if r["wid"] not in seen:
            seen.add(r["wid"])
            k = monday(r["date"])
            freq[k] = freq.get(k, 0) + 1
    muscle = defaultdict(int)
    for r in cur:
        muscle[r["group"]] += 1
    mq = Measurement.query.filter(Measurement.user_id == uid, Measurement.weight_kg.isnot(None))
    if since:
        mq = mq.filter(Measurement.date >= since)
    best, events = personal_records(rows)
    strength = OrderedDict()
    for r in cur:
        if r["ex_id"] == ex_id and r["w"] > 0:
            s = strength.setdefault(r["date"], dict(top=0, e1=0))
            s["top"] = max(s["top"], r["w"])
            s["e1"] = max(s["e1"], e1rm(r["w"], r["reps"]))
    c, p = totals(cur), totals(prev)
    comp = {k: dict(current=round(c[k], 1), previous=round(p[k], 1) if since else None,
                    change=(round((c[k] - p[k]) / p[k] * 100, 1) if since and p[k] else None)) for k in c}
    ex_counts = defaultdict(int)
    names = {}
    for r in rows:
        ex_counts[r["ex_id"]] += 1
        names[r["ex_id"]] = r["ex"]
    return dict(
        bucket="week" if weekly else "day",
        volume=dict(labels=[k.isoformat() for k in vol], data=[round(to_disp_w(v, units)) for v in vol.values()]),
        frequency=dict(labels=[k.isoformat() for k in freq], data=list(freq.values())),
        muscle=dict(labels=[g for g in GROUPS if g in muscle], data=[muscle[g] for g in GROUPS if g in muscle]),
        bodyweight=dict(labels=[m.date.isoformat() for m in mq.order_by(Measurement.date)],
                        data=[round(to_disp_w(m.weight_kg, units), 1) for m in mq.order_by(Measurement.date)]),
        strength=dict(labels=[d.isoformat() for d in strength],
                      top=[round(to_disp_w(v["top"], units), 1) for v in strength.values()],
                      e1rm=[round(to_disp_w(v["e1"], units), 1) for v in strength.values()]),
        compare=comp, has_previous=bool(since),
        prs=[dict(date=e["date"].isoformat(), ex=e["ex"], w=round(to_disp_w(e["w"], units), 1),
                  prev=round(to_disp_w(e["prev"], units), 1), reps=e["reps"])
             for e in reversed(events) if since is None or e["date"] >= since][:30],
        exercises=[dict(id=i, name=names[i]) for i in sorted(ex_counts, key=lambda k: -ex_counts[k])],
    )


def insights(uid, units):
    rows = set_rows(uid)
    if not rows:
        return []
    today = date.today()
    out = []
    wk, pw = monday(today), monday(today) - timedelta(days=7)
    v = lambda a, b: sum(r["reps"] * r["w"] for r in rows if a <= r["date"] < b)
    this, last = v(wk, today + timedelta(days=1)), v(pw, wk)
    if last > 0 and this > 0:
        ch = (this - last) / last * 100
        out.append("Volume this week is %+.0f%% vs the same week last time (%s vs %s %s)." % (
            ch, "{:,.0f}".format(to_disp_w(this, units)), "{:,.0f}".format(to_disp_w(last, units)),
            "lb" if units == "imperial" else "kg"))
    lastg = {}
    for r in rows:
        lastg[r["group"]] = r["date"]
    stale = sorted(((today - d).days, g) for g, d in lastg.items() if (today - d).days >= 10)
    for days, g in reversed(stale[-2:]):
        out.append("%s was last trained %d days ago." % (g, days))
    _, ev = personal_records(rows)
    if ev and (today - ev[-1]["date"]).days <= 14:
        e = ev[-1]
        out.append("Most recent PR: %s at %s (%s)." % (e["ex"], "{:g}".format(round(to_disp_w(e["w"], units), 1)), e["date"].strftime("%b %d")))
    return out
