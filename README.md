# Setwise: gym and fitness tracker

Flask + SQLAlchemy + Flask-Login + Flask-WTF + Chart.js. No Node, Redis, Docker or workers.
Nothing is pre-filled: a new account starts empty and every number comes from what the user logs.

## Features
Registration/login/logout, onboarding, dashboard (weekly ring, 12-week training grid, volume, streak, PRs, goals, insights),
workout logger (custom names, exercise picker, sets/reps/weight/rest, rest timer, notes, edit, delete, duplicate, templates),
exercise finder (80 built-in exercises with animated illustrations, body-map diagrams, descriptions and form tips; tap-a-muscle filter, favorites, quick view; custom exercises), progress (7d/30d/90d/6m/1y/all, previous-period comparison, strength curve with
estimated 1RM, muscle split, PR timeline), body measurements, goals, achievements, calendar, profile (picture, units kg/cm or lb/in, password change), CSV export, dark/light theme.

Not included: password reset by email (it needs an email service; PythonAnywhere free accounts can't send SMTP to arbitrary hosts). Logged-in users can change their password on the Profile page.

## Run locally
```bash
python -m venv venv && source venv/bin/activate      # Windows: venv\Scripts\activate
pip install -r requirements.txt
export SECRET_KEY="$(python -c 'import secrets; print(secrets.token_hex(32))')"
flask --app wsgi init-db      # creates tables, loads exercises + achievements (also runs automatically on start)
flask --app wsgi run --debug
```
Without `SECRET_KEY` a random one is generated per start (fine for trying it out; logins reset on restart).

## Deploy on PythonAnywhere
1. **Upload.** Open a Bash console and run `git clone <your repo> ~/setwise`, or use Files > Upload and unzip: `unzip setwise.zip -d ~`.
2. **Virtualenv.**
   ```bash
   mkvirtualenv setwise --python=python3.12     # use a version your account offers
   cd ~/setwise && pip install -r requirements.txt
   ```
3. **Web tab > Add a new web app** > Manual configuration > pick the same Python version.
   - *Source code / Working directory:* `/home/YOURNAME/setwise`
   - *Virtualenv:* `/home/YOURNAME/.virtualenvs/setwise`
4. **WSGI file** (link on the Web tab). Replace its contents with:
   ```python
   import os, sys
   path = "/home/YOURNAME/setwise"
   if path not in sys.path:
       sys.path.insert(0, path)

   os.environ["SECRET_KEY"] = "PASTE-A-LONG-RANDOM-STRING"      # python -c "import secrets; print(secrets.token_hex(32))"
   os.environ["SESSION_COOKIE_SECURE"] = "1"                    # you are on https
   # Optional MySQL (see below). Leave unset to use SQLite in instance/setwise.db
   # os.environ["DATABASE_URL"] = "mysql+pymysql://YOURNAME:DBPASSWORD@YOURNAME.mysql.pythonanywhere-services.com/YOURNAME$setwise?charset=utf8mb4"

   from wsgi import application
   ```
   Keep this file private; it holds your secret key. (A `.env`-style alternative: Web tab does not have an env var panel on all plans, so setting them in the WSGI file is the supported route.)
5. **Static files** (Web tab > Static files): URL `/static/` > Directory `/home/YOURNAME/setwise/app/static`.
6. **Database.**
   - *SQLite (default, simplest):* nothing to do. Tables are created on first load. To do it explicitly: `cd ~/setwise && workon setwise && flask --app wsgi init-db`.
   - *MySQL:* Databases tab > set a MySQL password > create database `setwise` (full name `YOURNAME$setwise`). Set `DATABASE_URL` as in the WSGI example, then run `flask --app wsgi init-db` in a Bash console with the same variable exported.
7. **Reload** the web app (green button on the Web tab). Visit `https://YOURNAME.pythonanywhere.com`.

Profile pictures are saved to `app/static/uploads/` (the folder must be writable; it is by default).

## Database initialisation and changes
- `flask --app wsgi init-db` runs `db.create_all()` and seeds missing exercises/achievements. It is safe to re-run.
- `create_all` adds new tables but does not alter existing ones. For future schema changes install Flask-Migrate
  (`pip install Flask-Migrate`, `Migrate(app, db)` in `create_app`), then `flask db init && flask db migrate && flask db upgrade`.
- Back up SQLite by copying `instance/setwise.db`; back up MySQL with `mysqldump` from the PythonAnywhere console.

## Exercise illustrations and the visual picker
Every built-in exercise has an original animated illustration (a drawn athlete with the right equipment moving through the start and end of a rep), generated in code by `app/figure.py`
from the poses in `app/figure_specs.py`. Nothing is copied from other sites. Illustrations are served at `/exercise-art/<key>.svg` (add `?a=1` to animate). To add one for a new built-in exercise,
add its name to `app/seed_data.py` (EXERCISES + META) and a pose entry with the same slug in `figure_specs.py`. Custom exercises use the body diagram, or a photo if the user uploads one.
In the workout logger, **Add exercise** opens a picture grid (search, muscle filters, favorites), **i** shows how it's done with the animation, and a quick-add strip shows recent, favorite or popular exercises.
To show the drawn illustrations instead of photos you uploaded earlier for built-in exercises, use **Admin > Built-in exercises > Use illustrations for all built-in exercises**, or run `flask --app wsgi clear-builtin-photos` (`--dry-run` previews). Only built-in exercises are affected; users' custom exercises, photos and workout data are never touched.
Every exercise shows three panels: the moving illustration, the front muscle map and the back muscle map. Custom exercises borrow the animation of the closest built-in movement (picked automatically from the name, muscle group and equipment, or chosen in the exercise form), and say so on screen.
`flask --app wsgi exercise-report` prints how many exercises exist (built-in vs custom and by whom), which lack an animation, and possible duplicates.
Cardio machines (treadmill, bike, rower) are not included because sets/reps/weight don't describe them; they would need a time/distance exercise type.

## Exercise finder and body maps
Every exercise shows an original body diagram (drawn in code, `app/bodymap.py`) with its main muscles in red and helper muscles in amber, plus difficulty, a one-line summary,
steps and form tips. The **Exercises** page is a finder: tap a muscle on the front/back body, filter by equipment, difficulty or favorites, search, open a quick view, or press Surprise me.
The workout picker shows the same thumbnails, muscles and tips. Uploaded photos replace the diagram thumbnail. Users choose muscles and difficulty for their own exercises, and admins can edit the built-in ones.
Existing databases gain the new columns automatically and built-in exercises are filled in on start (admin edits are never overwritten).

## Exercise images and how-to links
Any exercise can have a small image (uploaded PNG/JPG/WebP, decoded and resized to a <=320px JPEG) and an optional http/https how-to link (for example a MuscleWiki page),
shown on the library, exercise page and workout picker. Users edit their own custom exercises; admins edit built-in ones at **Admin > Built-in exercises**.
Images are uploads only (no hotlinking other sites). Files live in `app/static/uploads/exercises/`; back that folder up with the database. After updating run `pip install -r requirements.txt` (adds Pillow).

## AI coach (optional, off until you add a key)
Users pick what they want analysed (strengths, weaknesses, plateaus, muscle balance, consistency, next week's plan, or their own question) and get a report based on their own logged data.
- Set `ANTHROPIC_API_KEY` (from console.anthropic.com, needs billing). Locally: `$env:ANTHROPIC_API_KEY="..."` before `flask run`. On PythonAnywhere: add `os.environ["ANTHROPIC_API_KEY"] = "..."` to the WSGI file. Without a key the feature and its menu link stay hidden.
- Optional: `AI_MODEL` (default `claude-sonnet-5-5`), `AI_DAILY_LIMIT` (reports per user per day, default 5), `AI_GLOBAL_DAILY_LIMIT` (all users, default 200) to cap spend.
- Privacy: users must tick a consent box first. The summary sent contains training numbers, experience level and goal, never name, username or email. Reports are saved per user (they can delete them) and admins cannot read them.
- PythonAnywhere: free accounts can only reach sites on PythonAnywhere's allowlist, so check that `api.anthropic.com` is allowed (or request it) or use a paid account, which has unrestricted internet.

## Admin
Create the first admin from the command line (you are prompted for the password; nothing is hardcoded):
```bash
flask --app wsgi create-admin          # prompts for username, email, password (10+ chars)
flask --app wsgi make-admin SOMEUSER   # promote an existing user
flask --app wsgi remove-admin SOMEUSER
```
Log in normally, then open **Admin** in the sidebar (`/admin`). Admins can list/search users, see join date, last login and workout counts,
reset a user's password (a temporary password is shown once) and delete a user with all their data (type the username to confirm).
Open a user to see a read-only view of their workouts, logged exercises and personal records (weights in kg). Admins cannot edit user data,
and admin accounts can only be managed from the command line. If real people use your site, tell them in a privacy note that the site owner can view training data. Non-admins get a 404 on `/admin`.
**Overview** (`/admin/overview`): signups per week, active users per week (users who logged a workout), workouts per day, and a retention funnel (registered, first workout, second workout).
**User list:** filter (never logged in, no workouts, inactive 30+ days, admins), sort (newest, oldest, most workouts, last login, last seen, last workout, name), search, and CSV export of the filtered list.
**User page:** the same volume, frequency, strength and muscle-split charts the user sees, with a 7-day to all-time range selector.
Existing databases are upgraded automatically on start (new columns on `users`); no data is lost.

## Structure
```
wsgi.py  config.py  requirements.txt
app/__init__.py   app factory, CSRF, error pages, init-db command
app/models.py     User, Profile, Exercise, Workout, WorkoutExercise, SetEntry, Measurement, Goal, Achievement, UserAchievement
app/routes.py     all pages and JSON endpoints     app/services.py   volume, PRs, streaks, goals, achievements, analytics
app/forms.py      validated auth forms             app/seed_data.py  exercise library + achievements
app/templates/    Jinja pages    app/static/{css,js}/   styles, workout editor, progress charts
```

## Security notes
Passwords hashed with Werkzeug; CSRF on every form and JSON call; SQLAlchemy parameterised queries; server-side validation of every field;
every record lookup is filtered by the signed-in user (other users' IDs return 404); open-redirect-safe `next`; secrets come from environment variables;
uploads limited to 2 MB with extension + file-signature checks; HttpOnly, SameSite=Lax session cookies (Secure when `SESSION_COOKIE_SECURE=1`).

## How numbers are calculated
Volume = reps × weight per set, summed. A personal record is a set heavier than your best in any earlier workout for that exercise (your first time lifting something sets the baseline, not a PR).
Estimated 1RM = weight × (1 + reps/30). Streak = consecutive days with a workout, counting back from today (or yesterday). Weights are stored in kg and converted for display.
