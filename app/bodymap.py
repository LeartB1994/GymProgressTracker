"""Original body-diagram illustrations (SVG) that highlight the muscles an exercise works.
Drawn in code, so no third-party images are used. Shapes are defined for the right half and mirrored."""
from html import escape

REGIONS = {
    "chest": "Chest", "shoulders": "Shoulders", "rear_delts": "Rear delts", "traps": "Traps", "lats": "Lats",
    "mid_back": "Mid back", "lower_back": "Lower back", "biceps": "Biceps", "triceps": "Triceps", "forearms": "Forearms",
    "abs": "Abs", "obliques": "Obliques", "glutes": "Glutes", "quads": "Quads", "hamstrings": "Hamstrings", "calves": "Calves",
}
GROUP_DEFAULTS = {"Chest": ["chest"], "Back": ["lats", "mid_back", "traps"], "Shoulders": ["shoulders"], "Biceps": ["biceps"],
                  "Triceps": ["triceps"], "Legs": ["quads", "hamstrings"], "Glutes": ["glutes"], "Abs": ["abs", "obliques"],
                  "Calves": ["calves"], "Full body": ["quads", "glutes", "chest", "abs"]}
# region -> group (used to keep the older 10-group filter working)
REGION_GROUP = {"chest": "Chest", "shoulders": "Shoulders", "rear_delts": "Shoulders", "traps": "Back", "lats": "Back", "mid_back": "Back",
                "lower_back": "Back", "biceps": "Biceps", "triceps": "Triceps", "forearms": "Biceps", "abs": "Abs", "obliques": "Abs",
                "glutes": "Glutes", "quads": "Legs", "hamstrings": "Legs", "calves": "Calves"}

ARM_UP = "M112 88 L129 86 L127 122 Q120 128 113 122 Z"
DELT = "M113 58 Q131 58 132 80 L120 82 Q112 72 113 58 Z"
FOREARM = "M114 128 L128 128 Q132 150 127 190 Q121 196 116 190 Q112 160 114 128 Z"
THIGH = "M81 178 L109 178 Q114 216 105 260 L89 260 Q82 216 81 178 Z"
CALF = "M90 266 L104 266 Q109 300 100 334 L93 334 Q86 300 90 266 Z"

# (path, mirrored?)
FRONT = {
    "traps": [("M80 50 L89 52 L101 60 L84 66 L80 62 Z", True)],
    "chest": [("M82 62 Q98 58 113 64 Q114 88 100 94 Q88 94 82 88 Z", True)],
    "shoulders": [(DELT, True)], "biceps": [(ARM_UP, True)], "forearms": [(FOREARM, True)],
    "abs": [("M69 100 L91 100 L91 164 Q80 172 69 164 Z", False)],
    "obliques": [("M93 102 L106 106 Q103 134 106 168 L93 164 Z", True)],
    "quads": [(THIGH, True)], "calves": [(CALF, True)],
}
BACK = {
    "traps": [("M80 48 L90 52 L108 62 L98 80 L80 94 Z", True)],
    "rear_delts": [(DELT, True)], "triceps": [(ARM_UP, True)], "forearms": [(FOREARM, True)],
    "lats": [("M99 90 Q111 88 112 100 Q109 126 101 142 L98 132 Z", True)],
    "mid_back": [("M82 96 L96 90 L98 124 L82 128 Z", True)],
    "lower_back": [("M82 132 L96 130 Q98 150 95 168 L82 170 Z", True)],
    "glutes": [("M81 172 L109 172 Q114 192 105 206 Q92 210 81 202 Z", True)],
    "hamstrings": [("M82 208 L108 206 Q113 234 105 260 L89 260 Q83 236 82 208 Z", True)],
    "calves": [(CALF, True)],
}
BASE = [  # (path, mirrored?)
    ("M72 38 L88 38 L90 54 L70 54 Z", False),
    ("M46 58 Q80 46 114 58 L110 104 Q103 140 106 178 L54 178 Q57 140 50 104 Z", False),
    ("M113 58 Q131 58 132 80 L128 126 Q121 132 113 126 L110 84 Z", True),
    (FOREARM, True), (THIGH, True), (CALF, True),
]
FRONT_ONLY = {"chest", "abs", "obliques", "biceps", "quads"}
BACK_ONLY = {"lats", "mid_back", "lower_back", "triceps", "glutes", "hamstrings", "rear_delts"}
UPPER = {"chest", "shoulders", "rear_delts", "traps", "lats", "mid_back", "lower_back", "biceps", "triceps", "forearms", "abs", "obliques"}
LOWER = {"glutes", "quads", "hamstrings", "calves"}
C_BASE, C_IDLE, C_PRI, C_SEC = "#2c3644", "#3b485a", "#ff6a4d", "#ffb547"
MIRROR = ' transform="translate(160 0) scale(-1 1)"'


def parse(csv):
    return [r for r in (csv or "").split(",") if r in REGIONS]


def defaults(group):
    return GROUP_DEFAULTS.get(group, [])


def choose_view(primary):
    f = sum(1 for r in primary if r in FRONT_ONLY)
    b = sum(1 for r in primary if r in BACK_ONLY)
    return "back" if b > f else "front"


def crop_for(regions):
    s = set(regions)
    if s and s <= UPPER:
        return "0 0 160 196"
    if s and s <= LOWER:
        return "0 164 160 176"
    return "0 0 160 340"


def _shapes(items, extra=""):
    out = ""
    for d, mir in items:
        out += '<path d="%s"%s/>' % (d, extra)
        if mir:
            out += '<path d="%s"%s%s/>' % (d, extra, MIRROR)
    return out


def render(primary, secondary=(), view="front", crop="full", interactive=False, selected=None):
    """Return an <svg> string. crop: 'full' | 'auto'. interactive adds data-r attributes and CSS classes for JS."""
    primary, secondary = [r for r in primary if r in REGIONS], [r for r in secondary if r in REGIONS and r not in primary]
    vb = crop_for(primary + secondary) if crop == "auto" else "0 0 160 340"
    regions = FRONT if view == "front" else BACK
    label = ", ".join(REGIONS[r] for r in primary) or "no highlighted muscles"
    s = ['<svg xmlns="http://www.w3.org/2000/svg" viewBox="%s" class="bm%s" role="img" aria-label="%s, %s view">' % (
        vb, " interactive" if interactive else "", escape("Muscles worked: " + label), view)]
    s.append('<g fill="%s"><circle cx="80" cy="24" r="17"/>%s</g>' % (C_BASE, _shapes(BASE)))
    for key, items in regions.items():
        if interactive:
            cls = "r" + (" sel" if key == selected else "")
            s.append('<g class="%s" data-r="%s" tabindex="0" role="button" aria-label="%s"><title>%s</title>%s</g>' % (cls, key, REGIONS[key], REGIONS[key], _shapes(items)))
        else:
            fill = C_PRI if key in primary else (C_SEC if key in secondary else C_IDLE)
            s.append('<g fill="%s">%s</g>' % (fill, _shapes(items)))
    if view == "front":  # abs segments
        s.append('<g stroke="%s" stroke-width="1.2" opacity=".55" fill="none"><path d="M80 100 L80 168 M69 118 L91 118 M69 136 L91 136 M69 152 L91 152"/></g>' % C_BASE)
    else:  # spine
        s.append('<path d="M80 54 L80 170" stroke="%s" stroke-width="1.2" opacity=".6" fill="none"/>' % C_BASE)
    s.append("</svg>")
    return "".join(s)
