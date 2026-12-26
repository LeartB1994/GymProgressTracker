"""Original animated exercise illustrations: a small 2-D rig (side view) with forward/inverse kinematics.
Each exercise gives two poses (start, end); the SVG animates between them with SMIL, which also runs inside <img>."""
import math, re
from functools import lru_cache

HIP, SHO, ELB, WRI, KNE, ANK = (100, 96), (100, 46), (100, 74), (100, 100), (100, 138), (100, 178)
THIGH, SHIN, UARM, FARM, TORSO = 42, 40, 28, 26, 50
BODY, FAR, GOLD, GOLD_D, PROP, PROP_D, CABLE = "#5b8cff", "#3a56a8", "#f2b84b", "#b9852a", "#5c6a80", "#3f4b5e", "#8a97aa"
GROUND = 184


def rot(v, a):
    r = math.radians(a)
    return (v[0] * math.cos(r) - v[1] * math.sin(r), v[0] * math.sin(r) + v[1] * math.cos(r))


def ang(v):
    return math.degrees(math.atan2(v[1], v[0]))


def norm(a):
    while a > 180: a -= 360
    while a <= -180: a += 360
    return a


def dirv(a, l):
    return (l * math.cos(math.radians(a)), l * math.sin(math.radians(a)))


def two_link(o, t, l1, l2, flex):
    """Absolute directions (deg, y down) of two links reaching t from o. flex=+1: relative bend >= 0 (knee); -1: <= 0 (elbow)."""
    dx, dy = t[0] - o[0], t[1] - o[1]
    d = max(1e-6, min(math.hypot(dx, dy), l1 + l2 - 0.01))
    base = math.degrees(math.atan2(dy, dx))
    a = math.degrees(math.acos(max(-1, min(1, (l1 * l1 + d * d - l2 * l2) / (2 * l1 * d)))))
    sols = []
    for s in (1, -1):
        p1 = base + s * a
        e = (o[0] + dirv(p1, l1)[0], o[1] + dirv(p1, l1)[1])
        tt = (o[0] + d * math.cos(math.radians(base)), o[1] + d * math.sin(math.radians(base)))
        p2 = ang((tt[0] - e[0], tt[1] - e[1]))
        sols.append((p1, p2, norm(p2 - p1)))
    for p1, p2, rel in sols:
        if flex * rel >= -1e-6:
            return p1, p2
    return sols[0][0], sols[0][1]


def solve(p):
    """Pose dict -> joint angles (rotations in degrees, as used by SVG rotate) and key world points."""
    hip, r0, tr = p["hip"], p.get("rot", 0.0), p.get("tr", 0.0)
    tt = r0 + tr
    wt = lambda pt, a=tt: (hip[0] + rot((pt[0] - HIP[0], pt[1] - HIP[1]), a)[0], hip[1] + rot((pt[0] - HIP[0], pt[1] - HIP[1]), a)[1])
    shr = p.get("shr", 0.0)
    sho = wt((SHO[0], SHO[1] - shr))
    o = dict(tx=hip[0] - HIP[0], ty=hip[1] - HIP[1], rot=r0, tr=tr, shr=shr)
    legs = {}
    for sfx in ("", "2"):
        src = sfx if (("foot" + sfx) in p or ("hp" + sfx) in p) else ""
        if ("foot" + src) in p:
            p1, p2 = two_link(hip, p["foot" + src], THIGH, SHIN, +1)
            th, tk = p1 - 90 - r0, p2 - p1
        else:
            th, tk = -p.get("hp" + src, 0.0), p.get("kn" + src, 0.0)
        ph1, ph2 = 90 + r0 + th, 90 + r0 + th + tk
        fw = p.get("fw" + sfx, p.get("fw")) if ("fw" + sfx) in p or "fw" in p else None
        ta = (fw - (ph2 - 90)) if fw is not None else p.get("an" + src, 0.0)
        ankle = (hip[0] + dirv(ph1, THIGH)[0] + dirv(ph2, SHIN)[0], hip[1] + dirv(ph1, THIGH)[1] + dirv(ph2, SHIN)[1])
        legs[sfx] = (th, tk, ta, ankle)
    o.update(hp=legs[""][0], kn=legs[""][1], an=legs[""][2], hp2=legs["2"][0], kn2=legs["2"][1], an2=legs["2"][2], foot=legs[""][3])
    tgt = p.get("hand") or (wt(p["handT"]) if "handT" in p else None)
    if tgt:
        p1, p2 = two_link(sho, tgt, UARM, FARM, -1)
        ts, te = p1 - 90 - tt, p2 - p1
    else:
        ts, te = -p.get("sh", 0.0), -p.get("el", 0.0)
        p1, p2 = 90 + tt + ts, 90 + tt + ts + te
    o.update(sh=ts, el=te, hand=(sho[0] + dirv(p1, UARM)[0] + dirv(p2, FARM)[0], sho[1] + dirv(p1, UARM)[1] + dirv(p2, FARM)[1]))
    return o


ROT_KEYS = ["rot", "tr", "hp", "kn", "an", "hp2", "kn2", "an2", "sh", "el"]


def eq_svg(kind, cx, cy):
    if kind == "bb":
        return '<circle cx="%g" cy="%g" r="15" fill="%s" stroke="%s" stroke-width="2"/><circle cx="%g" cy="%g" r="3" fill="%s"/>' % (cx, cy, GOLD, GOLD_D, cx, cy, GOLD_D)
    if kind == "ez":
        return '<circle cx="%g" cy="%g" r="11" fill="%s" stroke="%s" stroke-width="2"/><circle cx="%g" cy="%g" r="2.5" fill="%s"/>' % (cx, cy, GOLD, GOLD_D, cx, cy, GOLD_D)
    if kind == "db":
        return '<circle cx="%g" cy="%g" r="7.5" fill="%s" stroke="%s" stroke-width="2"/>' % (cx, cy, GOLD, GOLD_D)
    if kind == "kb":
        return '<circle cx="%g" cy="%g" r="9" fill="%s" stroke="%s" stroke-width="2"/><path d="M%g %g q4 -9 8 0" fill="none" stroke="%s" stroke-width="2.4"/>' % (cx, cy + 5, GOLD, GOLD_D, cx - 4, cy - 2, GOLD_D)
    if kind == "wheel":
        return '<circle cx="%g" cy="%g" r="9" fill="%s" stroke="%s" stroke-width="2"/><circle cx="%g" cy="%g" r="2" fill="%s"/>' % (cx, cy + 2, PROP_D, PROP, cx, cy + 2, PROP)
    return '<circle cx="%g" cy="%g" r="3.6" fill="%s" stroke="%s" stroke-width="1.5"/>' % (cx, cy, CABLE, PROP_D)  # handle


def fmt(vals, cx=None, cy=None, kind="rot"):
    if kind == "rot":
        return ";".join("%.1f %g %g" % (v, cx, cy) for v in vals)
    return ";".join("%.1f %.1f" % v for v in vals)


TIMING = 'dur="2.8s" repeatCount="indefinite" keyTimes="0;.14;.5;.64;1" calcMode="spline" keySplines="0 0 1 1;.45 0 .25 1;0 0 1 1;.45 0 .25 1"'


def anim_rot(a, b, cx, cy, animate):
    if not animate or abs(a - b) < 0.3:
        return ' transform="rotate(%.1f %g %g)"' % (a, cx, cy), ""
    return ' transform="rotate(%.1f %g %g)"' % (a, cx, cy), '<animateTransform attributeName="transform" type="rotate" values="%s" %s/>' % (fmt([a, a, b, b, a], cx, cy), TIMING)


def group(a, b, cx, cy, inner, animate):
    t, an = anim_rot(a, b, cx, cy, animate)
    return "<g%s>%s%s</g>" % (t, an, inner)


def line(p, q, w, c):
    return '<line x1="%g" y1="%g" x2="%g" y2="%g" stroke="%s" stroke-width="%g" stroke-linecap="round"/>' % (p[0], p[1], q[0], q[1], c, w)


def leg(a, b, k, fl, animate, color, tw=14, sw=11):
    ankle = group(a[2], b[2], ANK[0], ANK[1], line((100, 181), (116, 181), 7, color) + line((97, 181), (100, 176), 7, color), animate)
    knee = group(a[1], b[1], KNE[0], KNE[1], line(KNE, ANK, sw, color) + ankle, animate)
    return group(a[0], b[0], HIP[0], HIP[1], line(HIP, KNE, tw, color) + knee, animate)


@lru_cache(maxsize=512)
def render_spec(key, animate=True):
    from .figure_specs import SPECS
    s = SPECS[key]
    A, B = solve(s["A"]), solve(s["B"])
    for k in ROT_KEYS + ["shr"]:  # take the short way round
        B[k] = A[k] + norm(B[k] - A[k])
    show = s.get("show", "mid")
    if not animate:
        w = {"A": 0.0, "B": 1.0}.get(show, 0.5)
        A = {k: (A[k] * (1 - w) + B[k] * w if k not in ("hand", "foot") else A[k]) for k in A}
        B = A
    eqk = s.get("eq")
    hand_eq = eq_svg(eqk[1], 100, 104) if eqk and eqk[0] == "hand" else ""
    torso_eq = eq_svg(eqk[1], *eqk[2]) if eqk and eqk[0] == "torso" else ""
    arm = group(A["el"], B["el"], ELB[0], ELB[1], line(ELB, WRI, 8.5, BODY) + hand_eq + '<circle cx="100" cy="103" r="4.6" fill="%s"/>' % BODY, animate)
    arm = group(A["sh"], B["sh"], SHO[0], SHO[1], line(SHO, ELB, 9.5, BODY) + arm, animate)
    if animate and abs(A["shr"] - B["shr"]) > 0.3:
        arm = '<g transform="translate(0 %.1f)"><animateTransform attributeName="transform" type="translate" values="%s" %s/>%s</g>' % (-A["shr"], fmt([(0, -A["shr"]), (0, -A["shr"]), (0, -B["shr"]), (0, -B["shr"]), (0, -A["shr"])], kind="tr"), TIMING, arm)
    else:
        arm = '<g transform="translate(0 %.1f)">%s</g>' % (-A["shr"], arm)
    torso_inner = "".join(s.get("tprops", ())) + line(HIP, (100, 52), 22, BODY) + '<circle cx="100" cy="29" r="10.5" fill="%s"/>' % BODY + line((100, 40), (100, 50), 7, BODY) + torso_eq + arm
    torso = group(A["tr"], B["tr"], HIP[0], HIP[1], torso_inner, animate)
    far = leg((A["hp2"], A["kn2"], A["an2"]), (B["hp2"], B["kn2"], B["an2"]), 0, 0, animate, FAR, 13, 10)
    near = leg((A["hp"], A["kn"], A["an"]), (B["hp"], B["kn"], B["an"]), 0, 0, animate, BODY)
    body = group(A["rot"], B["rot"], HIP[0], HIP[1], far + near + torso, animate)
    if animate and (abs(A["tx"] - B["tx"]) > 0.3 or abs(A["ty"] - B["ty"]) > 0.3):
        body = '<g transform="translate(%.1f %.1f)"><animateTransform attributeName="transform" type="translate" values="%s" %s/>%s</g>' % (
            A["tx"], A["ty"], fmt([(A["tx"], A["ty"]), (A["tx"], A["ty"]), (B["tx"], B["ty"]), (B["tx"], B["ty"]), (A["tx"], A["ty"])], kind="tr"), TIMING, body)
    else:
        body = '<g transform="translate(%.1f %.1f)">%s</g>' % (A["tx"], A["ty"], body)
    cab = ""
    if s.get("cable"):
        ax, ay = s["cable"]
        src = "foot" if s.get("cable_from") == "foot" else "hand"
        pa, pb = A[src], B[src]
        an = ('<animate attributeName="x2" values="%s" %s/><animate attributeName="y2" values="%s" %s/>' % (
            ";".join("%.1f" % v for v in (pa[0], pa[0], pb[0], pb[0], pa[0])), TIMING, ";".join("%.1f" % v for v in (pa[1], pa[1], pb[1], pb[1], pa[1])), TIMING)) if animate and (abs(pa[0] - pb[0]) + abs(pa[1] - pb[1]) > 0.5) else ""
        cab = '<line x1="%g" y1="%g" x2="%.1f" y2="%.1f" stroke="%s" stroke-width="1.8">%s</line><circle cx="%g" cy="%g" r="5" fill="%s" stroke="%s" stroke-width="2"/>' % (ax, ay, pa[0], pa[1], CABLE, an, ax, ay, PROP_D, PROP)
    floor = '<line x1="8" y1="%d" x2="192" y2="%d" stroke="%s" stroke-width="2" stroke-linecap="round" opacity=".5"/>' % (GROUND, GROUND, PROP)
    return ('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 -20 200 220" role="img" aria-label="%s illustration">%s%s%s%s</svg>'
            % (key.replace("-", " "), floor, "".join(s.get("props", ())), cab, body))


def slug(name):
    return re.sub(r"[^a-z0-9]+", "-", name.lower().replace("'", "")).strip("-")


def has(key):
    from .figure_specs import SPECS
    return key in SPECS


# ---- picking the closest illustration for exercises that don't have their own (custom exercises) ----
GROUP_DEFAULT = {"Chest": "barbell-bench-press", "Back": "barbell-row", "Shoulders": "dumbbell-shoulder-press", "Biceps": "barbell-curl",
                 "Triceps": "triceps-pushdown", "Legs": "back-squat", "Glutes": "hip-thrust", "Abs": "crunch", "Calves": "standing-calf-raise",
                 "Full body": "kettlebell-swing"}
_STOP = {"the", "a", "an", "of", "and", "with", "to", "on", "for", "in", "exercise", "variation"}


def _words(s):
    ws = {w for w in re.findall(r"[a-z]+", (s or "").lower().replace("'", "")) if w not in _STOP and len(w) > 1}
    return {w[:-1] if w.endswith("s") and len(w) > 3 else w for w in ws}


@lru_cache(maxsize=1)
def _catalog():
    from .seed_data import EXERCISES
    return [(slug(n), _words(n), g, (eq or "").lower()) for n, g, eq, _ in EXERCISES]


def suggest_art(name, group, equipment=None):
    """Closest built-in illustration key for a custom exercise: shared name words first, then muscle group and equipment."""
    from .figure_specs import SPECS
    nt, eq = _words(name), (equipment or "").lower()
    best, best_score = None, 0
    for key, bt, g, e in _catalog():
        if key not in SPECS:
            continue
        ov = len(nt & bt)
        if ov == 0 or (ov < 2 and g != group):
            continue
        score = 3 * ov + (2 if g == group else 0) + (1 if eq and e == eq else 0)
        if score > best_score:
            best, best_score = key, score
    if best:
        return best
    same = [(key, e) for key, bt, g, e in _catalog() if g == group and key in SPECS]
    for key, e in same:
        if eq and e == eq:
            return key
    return GROUP_DEFAULT.get(group, "kettlebell-swing")
