"""Start (A) and end (B) poses per exercise. World coords: 200 wide, floor at y=184, ankle height 178 when standing."""
import math
from .figure import PROP, PROP_D, BODY, GOLD, GROUND, TORSO

G = 178
SPECS = {}


def X(key, A, B, base=None, **kw):
    base = base or {}
    SPECS[key] = dict(A=dict(base, **A), B=dict(base, **B), **kw)


def bench(x1, x2, top):
    return ('<rect x="%g" y="%g" width="%g" height="9" rx="4" fill="%s"/><rect x="%g" y="%g" width="5" height="%g" fill="%s"/><rect x="%g" y="%g" width="5" height="%g" fill="%s"/>'
            % (x1, top, x2 - x1, PROP, x1 + 8, top + 9, GROUND - top - 9, PROP_D, x2 - 13, top + 9, GROUND - top - 9, PROP_D))


def box(x1, x2, top):
    return '<rect x="%g" y="%g" width="%g" height="%g" rx="3" fill="%s"/>' % (x1, top, x2 - x1, GROUND - top, PROP)


def bar(x1, x2, y):
    return ('<line x1="%g" y1="%g" x2="%g" y2="%g" stroke="%s" stroke-width="4" stroke-linecap="round"/><line x1="%g" y1="%g" x2="%g" y2="%g" stroke="%s" stroke-width="3"/>'
            % (x1, y, x2, y, PROP, x1, y, x1, GROUND, PROP_D))


def pad(x1, y1, x2, y2, w=10):
    return '<line x1="%g" y1="%g" x2="%g" y2="%g" stroke="%s" stroke-width="%g" stroke-linecap="round"/>' % (x1, y1, x2, y2, PROP, w)


def post(x, top):
    return '<rect x="%g" y="%g" width="5" height="%g" fill="%s"/>' % (x, top, GROUND - top, PROP_D)


STAND = dict(hip=(100, 96), foot=(100, G), fw=0)
LY = dict(hip=(122, 138), rot=-90, foot=(152, G), fw=0)
BENCH = bench(40, 172, 149)


def line_body(ankle, a):
    """Rigid straight body from an ankle point rising at `a` degrees (plank / push-up)."""
    r = math.radians(a)
    return dict(hip=(ankle[0] + 82 * math.cos(r), ankle[1] - 82 * math.sin(r)), rot=90 - a, foot=ankle)


# ---- chest ----
X("barbell-bench-press", dict(hand=(78, 122)), dict(hand=(72, 86)), LY, eq=("hand", "bb"), props=[BENCH])
X("dumbbell-bench-press", dict(hand=(78, 122)), dict(hand=(72, 86)), LY, eq=("hand", "db"), props=[BENCH])
X("close-grip-bench-press", dict(hand=(82, 124)), dict(hand=(74, 86)), LY, eq=("hand", "bb"), props=[BENCH])
X("dumbbell-fly", dict(hand=(74, 90)), dict(hand=(98, 120)), LY, eq=("hand", "db"), props=[BENCH])
INC = dict(hip=(116, 138), rot=-50, foot=(152, G), fw=0)
X("incline-dumbbell-press", dict(hand=(88, 100)), dict(hand=(80, 54)), INC, eq=("hand", "db"), props=[pad(120, 146, 58, 96, 12), pad(98, 150, 126, 150, 10), post(116, 156)])
X("incline-barbell-bench-press", dict(hand=(88, 100)), dict(hand=(80, 54)), INC, eq=("hand", "bb"), props=[pad(120, 146, 58, 96, 12), pad(98, 150, 126, 150, 10), post(116, 156)])
X("push-up", dict(hand=(148, 176), **line_body((28, G), 25)), dict(hand=(148, 176), **line_body((28, G), 12)))
X("diamond-push-up", dict(hand=(148, 176), **line_body((28, G), 25)), dict(hand=(148, 176), **line_body((28, G), 12)))
X("plank", dict(hand=(160, 176), **line_body((28, G), 24)), dict(hand=(160, 176), **line_body((28, G), 22)))
X("squat-stub", dict(), dict(), STAND)

# ---- squats, hinges, lunges ----
def sq(key, Bhip, Btr, eq, handT, A_tr=0, **kw):
    X(key, dict(hip=(100, 96), tr=A_tr, handT=handT), dict(hip=Bhip, tr=Btr, handT=handT), dict(foot=(100, G), fw=0), eq=eq, **kw)

sq("back-squat", (76, 134), 38, ("torso", "bb", (96, 48)), (102, 50), 3)
sq("front-squat", (82, 130), 22, ("torso", "bb", (110, 52)), (110, 56))
sq("goblet-squat", (80, 130), 25, ("hand", "db"), (110, 62))
sq("thruster-stub", (80, 130), 25, ("hand", "db"), (110, 62))
del SPECS["thruster-stub"], SPECS["squat-stub"]
HB = dict(rot=-15, foot=(116, G), fw=0)
X("hack-squat", dict(hip=(98, 98), handT=(104, 58)), dict(hip=(86, 138), handT=(104, 58)), HB, tprops=[pad(86, 100, 86, 40, 9)], props=[pad(56, 80, 130, 160, 3)])
LP = dict(hip=(70, 146), rot=-58, fw=-55, handT=(106, 94))
X("leg-press", dict(foot=(96, 106)), dict(foot=(128, 92)), LP, tprops=[pad(88, 100, 88, 36, 9)], props=[pad(30, 160, 150, 74, 3), pad(112, 90, 132, 56, 6)])
X("romanian-deadlift", dict(hip=(100, 96), hand=(102, 106)), dict(hip=(76, 100), tr=68, hand=(116, 132)), dict(foot=(100, G), fw=0), eq=("hand", "bb"))
X("deadlift", dict(hip=(82, 120), tr=55, hand=(112, 142)), dict(hip=(100, 96), hand=(102, 106)), dict(foot=(100, G), fw=0), eq=("hand", "bb"))
X("sumo-deadlift", dict(hip=(96, 124), tr=38, hand=(110, 142)), dict(hip=(100, 96), hand=(102, 106)), dict(foot=(100, G), fw=0), eq=("hand", "bb"))
X("good-morning", dict(hip=(100, 96), tr=2, handT=(102, 50)), dict(hip=(74, 102), tr=72, handT=(102, 50)), dict(foot=(100, G), fw=0), eq=("torso", "bb", (96, 48)))
X("walking-lunge", dict(hip=(100, 96), foot=(100, G), foot2=(100, G), hand=(100, 104)), dict(hip=(94, 138), foot=(132, G), foot2=(58, 170), fw2=40, hand=(94, 142)), dict(fw=0), eq=("hand", "db"))
X("reverse-lunge", dict(hip=(100, 96), foot=(100, G), foot2=(100, G), hand=(100, 104)), dict(hip=(90, 138), foot=(122, G), foot2=(50, 168), fw2=40, hand=(90, 142)), dict(fw=0), eq=("hand", "db"))
X("step-up", dict(hip=(112, 104), foot=(98, G), foot2=(138, 150), fw=0, fw2=0, hand=(112, 108)), dict(hip=(138, 72), foot=(124, 128), foot2=(138, 150), fw2=0, hand=(138, 78)), eq=("hand", "db"), props=[box(118, 176, 154)])
X("bulgarian-split-squat", dict(hip=(102, 98), foot=(128, G), foot2=(62, 136), fw=0, fw2=30, hand=(102, 106)), dict(hip=(98, 134), foot=(128, G), foot2=(62, 136), fw=0, fw2=30, hand=(98, 142)), eq=("hand", "db"), props=[bench(14, 70, 141)])
SEAT = [bench(44, 108, 150), pad(60, 150, 62, 92, 10)]
LE = dict(hip=(82, 138), rot=-4, tr=0)
X("leg-extension", dict(foot=(124, 178)), dict(foot=(160, 140)), LE, props=SEAT)
X("seated-leg-curl", dict(foot=(160, 148)), dict(foot=(116, 176)), LE, props=SEAT)
X("lying-leg-curl", dict(foot=(26, 150)), dict(foot=(84, 96)), dict(hip=(108, 150), rot=90), props=[bench(30, 184, 163)])
X("cable-kickback", dict(foot=(106, 150)), dict(foot=(48, 150)), dict(hip=(98, 98), tr=25, foot2=(100, G), fw2=0, handT=(110, 62)), cable=(12, 176), cable_from="foot")
DK = dict(hip=(78, 136), rot=88, hand=(130, 176), hp2=88, kn2=90)
X("donkey-kick", dict(foot=(46, 162)), dict(foot=(14, 122)), DK)

# ---- pulling ----
PUB = bar(88, 140, -4)
for k in ("pull-up", "chin-up"):
    X(k, dict(hip=(112, 100), foot=(106, 170)), dict(hip=(110, 72), tr=-6, foot=(96, 140)), dict(hand=(112, -4)), props=[PUB])
LPD = dict(hip=(92, 142), tr=-10, foot=(128, 172), fw=0)
X("lat-pulldown", dict(hand=(112, 38)), dict(hand=(100, 84)), LPD, eq=("hand", "handle"), cable=(118, -8), props=[bench(64, 112, 150), pad(104, 128, 134, 128, 9)])
X("seated-cable-row", dict(hip=(70, 150), tr=22, hand=(140, 112)), dict(hip=(70, 150), tr=-4, hand=(88, 114)), dict(foot=(148, 150)), eq=("hand", "handle"), cable=(192, 112), props=[bench(30, 96, 160), pad(152, 128, 152, 178, 6)])
OA = dict(hip=(90, 110), tr=80, foot=(100, G), fw=0)
X("one-arm-dumbbell-row", dict(hand=(141, 152)), dict(hand=(124, 108)), OA, eq=("hand", "db"), props=[bench(112, 178, 158)])
BR = dict(foot=(100, G), fw=0)
X("barbell-row", dict(hip=(84, 108), tr=65, hand=(124, 140)), dict(hip=(84, 108), tr=65, hand=(110, 106)), BR, eq=("hand", "bb"))
X("t-bar-row", dict(hip=(84, 110), tr=55, hand=(122, 132)), dict(hip=(84, 110), tr=55, hand=(108, 100)), BR, eq=("hand", "bb"))
X("chest-supported-row", dict(hand=(156, 100)), dict(hand=(104, 100)), dict(hip=(96, 142), tr=12, foot=(130, 172), fw=0), eq=("hand", "handle"), props=[bench(66, 114, 150), pad(122, 70, 122, 114, 10)])
X("back-extension", dict(tr=60), dict(tr=-4), dict(hip=(100, 110), rot=80, foot=(24, 126), handT=(106, 56)), props=[pad(88, 126, 112, 98, 12), pad(20, 112, 20, 150, 6)])
# ---- shoulders ----
X("overhead-press", dict(handT=(108, 50)), dict(hand=(102, 2)), STAND, eq=("hand", "bb"))
X("arnold-press", dict(handT=(110, 56)), dict(hand=(102, 0)), STAND, eq=("hand", "db"))
X("dumbbell-shoulder-press", dict(hand=(112, 54)), dict(hand=(104, 0)), dict(hip=(98, 136), rot=-6, foot=(126, 172), fw=0), eq=("hand", "db"), props=[bench(70, 126, 146), pad(84, 142, 88, 80, 10)])
X("front-raise", dict(sh=0, el=4), dict(sh=88, el=4), STAND, eq=("hand", "db"))
X("dumbbell-lateral-raise", dict(sh=0, el=14), dict(sh=82, el=14), STAND, eq=("hand", "db"))
X("rear-delt-fly", dict(hand=(126, 138)), dict(hand=(140, 124)), dict(hip=(84, 108), tr=65, foot=(100, G), fw=0), eq=("hand", "db"))
X("upright-row", dict(hand=(104, 104)), dict(hand=(108, 58)), STAND, eq=("hand", "bb"))
X("dumbbell-shrug", dict(sh=0, el=0, shr=0), dict(sh=0, el=0, shr=9), STAND, eq=("hand", "db"))
X("face-pull", dict(hand=(136, 44)), dict(hand=(110, 36)), STAND, eq=("hand", "handle"), cable=(192, 40))
# ---- arms ----
X("barbell-curl", dict(sh=0, el=6), dict(sh=0, el=140), STAND, eq=("hand", "ez"))
X("dumbbell-hammer-curl", dict(sh=0, el=6), dict(sh=0, el=140), STAND, eq=("hand", "db"))
X("cable-curl", dict(sh=0, el=6), dict(sh=0, el=140), STAND, eq=("hand", "handle"), cable=(150, 172))
X("preacher-curl", dict(hand=(150, 112)), dict(hand=(122, 76)), dict(hip=(90, 140), tr=20, foot=(116, 172), fw=0), eq=("hand", "ez"), props=[bench(58, 108, 150), pad(116, 104, 142, 126, 13)])
X("incline-dumbbell-curl", dict(hand=(86, 156)), dict(hand=(110, 122)), dict(hip=(112, 140), rot=-45, foot=(146, G), fw=0), eq=("hand", "db"), props=[pad(116, 146, 66, 96, 12), pad(94, 150, 122, 150, 10), post(112, 156)])
X("triceps-pushdown", dict(sh=0, el=95), dict(sh=0, el=4), dict(STAND, tr=8), eq=("hand", "handle"), cable=(140, -10))
X("skull-crusher", dict(hand=(58, 118)), dict(hand=(72, 86)), LY, eq=("hand", "ez"), props=[BENCH])
X("overhead-triceps-extension", dict(sh=170, el=140), dict(sh=176, el=6), STAND, eq=("hand", "db"))
X("bench-dip", dict(hip=(100, 132), tr=-10, hand=(84, 141), foot=(146, G), fw=0), dict(hip=(100, 154), tr=-10, hand=(84, 141), foot=(146, G), fw=0), props=[bench(30, 96, 146)])
X("triceps-kickback", dict(sh=-20, el=90), dict(sh=-20, el=0), dict(hip=(88, 108), tr=70, foot=(100, G), fw=0), eq=("hand", "db"))

# ---- chest extras, core, glutes, calves, full body ----
X("cable-fly", dict(hand=(84, 64)), dict(hand=(128, 72)), dict(STAND, tr=5), eq=("hand", "handle"), cable=(96, -8))
X("machine-chest-press", dict(hand=(112, 92)), dict(hand=(150, 92)), dict(hip=(96, 140), rot=-4, foot=(128, 172), fw=0), eq=("hand", "handle"), props=[bench(64, 112, 150), pad(84, 148, 86, 84, 10)])
X("chest-dip", dict(hip=(112, 96), rot=8, foot=(88, 142)), dict(hip=(98, 122), tr=22, foot=(74, 160)), dict(hand=(118, 100)), props=[bar(104, 136, 102)])
X("hanging-leg-raise", dict(foot=(112, 182)), dict(foot=(192, 100)), dict(hip=(112, 100), hand=(112, -4)), props=[PUB])
X("russian-twist", dict(hand=(128, 108)), dict(hand=(112, 92)), dict(hip=(96, 150), rot=-25, foot=(150, 120)), eq=("hand", "db"))
KN = dict(hp=0, kn=90, an=0)
X("cable-crunch", dict(hip=(96, 134), tr=-5), dict(hip=(96, 134), tr=55), dict(handT=(104, 32), **KN), eq=("hand", "handle"), cable=(104, -12))
HT = dict(foot=(138, G), fw=0, handT=(104, 92))
X("hip-thrust", dict(hip=(112, 152), rot=-60), dict(hip=(118, 118), rot=-100), HT, eq=("torso", "bb", (100, 92)), props=[bench(30, 92, 134)])
X("glute-bridge", dict(hip=(118, 170), rot=-90), dict(hip=(116, 138), rot=-115), dict(foot=(146, G), fw=0))
X("cable-pull-through", dict(hip=(74, 104), tr=60, hand=(100, 124)), dict(hip=(100, 96), hand=(104, 108)), dict(foot=(100, G), fw=0), eq=("hand", "handle"), cable=(10, 170))
X("standing-calf-raise", dict(hip=(100, 96), foot=(100, G), fw=0, sh=0, el=0), dict(hip=(100, 86), foot=(100, 168), fw=40, sh=0, el=0), eq=("hand", "db"))
X("seated-calf-raise", dict(foot=(130, G), fw=0), dict(foot=(130, 168), fw=40), dict(hip=(88, 140)), props=[bench(56, 110, 150), pad(114, 130, 148, 130, 11)])
X("donkey-calf-raise", dict(hip=(80, 100), foot=(96, G), fw=0), dict(hip=(80, 92), foot=(96, 168), fw=40), dict(tr=80, hand=(150, 128)), props=[box(138, 180, 134)])
X("single-leg-calf-raise", dict(hip=(100, 96), foot=(100, G), fw=0), dict(hip=(100, 86), foot=(100, 168), fw=40), dict(foot2=(82, 146), sh=0, el=0), eq=("hand", "db"))
FL = dict(hip=(122, 166), rot=-90, foot=(152, G), fw=0)
X("crunch", dict(tr=0), dict(tr=32), dict(FL, handT=(98, 30)))
X("sit-up", dict(tr=0), dict(tr=82), dict(FL, handT=(106, 58)))
X("bicycle-crunch", dict(foot=(136, 132), foot2=(186, 160)), dict(foot=(186, 160), foot2=(136, 132)), dict(hip=(122, 166), rot=-90, tr=28, handT=(98, 30)))
X("mountain-climber", dict(foot2=(122, 152), **line_body((28, G), 25)), dict(foot=(122, 152), foot2=(28, G), **{k: v for k, v in line_body((28, G), 25).items() if k != "foot"}), dict(hand=(148, 176)))
X("ab-wheel-rollout", dict(hip=(72, 134), tr=72, hand=(126, 172), hp=0, kn=90), dict(hip=(108, 152), tr=84, hand=(178, 176), hp=-56.3, kn=33.7), dict(an=0), eq=("hand", "wheel"))
X("lying-leg-raise", dict(foot=(192, 170)), dict(foot=(110, 88)), dict(hip=(110, 170), rot=-90))
X("clean-and-press", dict(hip=(82, 120), tr=55, hand=(112, 142)), dict(hip=(100, 96), hand=(102, 2)), dict(foot=(100, G), fw=0), eq=("hand", "bb"))
X("kettlebell-swing", dict(hip=(80, 110), tr=50, hand=(112, 118)), dict(hip=(100, 96), tr=-3, hand=(152, 62)), dict(foot=(100, G), fw=0), eq=("hand", "kb"))
X("burpee", dict(hip=(100, 96), foot=(100, G), fw=0, hand=(106, 14)), dict(hand=(148, 176), **line_body((28, G), 14)))
X("farmers-carry", dict(foot=(116, G), foot2=(84, G), sh=0, el=0), dict(foot=(84, G), foot2=(116, G), sh=0, el=0), dict(hip=(100, 96), fw=0, fw2=0), eq=("hand", "db"))
X("thruster", dict(hip=(82, 130), tr=22, handT=(110, 56)), dict(hip=(100, 96), hand=(102, 2)), dict(foot=(100, G), fw=0), eq=("hand", "bb"))
X("box-jump", dict(hip=(82, 128), tr=40, hand=(66, 112), foot=(96, G), fw=0), dict(hip=(142, 62), hand=(162, 56), foot=(142, 144), fw=0), props=[box(112, 172, 150)])
