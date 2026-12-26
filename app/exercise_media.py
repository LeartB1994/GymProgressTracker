"""Exercise images (small thumbnails) and how-to links. Shared by user and admin exercise forms."""
import os, uuid
from urllib.parse import urlparse
from flask import current_app
from sqlalchemy import or_, func
from PIL import Image, ImageOps, UnidentifiedImageError
from . import db
from .models import Exercise
from . import services as S
from . import bodymap as BM
from . import figure as FG

Image.MAX_IMAGE_PIXELS = 25_000_000  # refuse decompression bombs


def images_dir():
    path = os.path.join(current_app.static_folder, "uploads", "exercises")
    os.makedirs(path, exist_ok=True)
    return path


def save_image(f):
    """Validate by actually decoding the file, then store a <=320px JPEG. Returns (filename, error)."""
    try:
        img = Image.open(f.stream)
        img.verify()
        f.stream.seek(0)
        img = Image.open(f.stream)
        if img.format not in ("PNG", "JPEG", "WEBP"):
            return None, "Use a PNG, JPG or WebP image."
        img = ImageOps.exif_transpose(img)
        if img.mode in ("RGBA", "LA", "P"):
            rgba = img.convert("RGBA")
            bg = Image.new("RGB", rgba.size, (255, 255, 255))
            bg.paste(rgba, mask=rgba.split()[-1])
            img = bg
        else:
            img = img.convert("RGB")
        img.thumbnail((320, 320))
        name = "ex_%s.jpg" % uuid.uuid4().hex[:14]
        img.save(os.path.join(images_dir(), name), "JPEG", quality=82, optimize=True)
        return name, None
    except (UnidentifiedImageError, Image.DecompressionBombError, OSError, ValueError, SyntaxError):
        return None, "That file isn't a valid image."


def delete_image(name):
    if name and os.path.basename(name) == name:
        try:
            os.remove(os.path.join(images_dir(), name))
        except OSError:
            pass


def validate_link(raw):
    raw = (raw or "").strip()
    if not raw:
        return None, None
    u = urlparse(raw)
    if len(raw) > 300 or any(c.isspace() for c in raw) or u.scheme not in ("http", "https") or not u.netloc or "." not in u.netloc:
        return None, "The how-to link must be a full web address starting with http:// or https://."
    return raw, None


def apply_form(ex, form, files, owner_id):
    """Validate and apply the exercise form to `ex` (not committed). owner_id=None edits a built-in exercise. Returns an error string or None."""
    name = form.get("name", "").strip()[:80]
    group = form.get("muscle_group")
    if not name or group not in S.GROUPS:
        return "Add a name and choose a muscle group."
    dup = Exercise.query.filter(or_(Exercise.user_id.is_(None), Exercise.user_id == owner_id), func.lower(Exercise.name) == name.lower())
    if ex.id:
        dup = dup.filter(Exercise.id != ex.id)
    if dup.first():
        return "An exercise with that name already exists."
    link, err = validate_link(form.get("link_url"))
    if err:
        return err
    new_image, remove = None, form.get("remove_image") == "1"
    up = files.get("image")
    if up and up.filename:
        new_image, err = save_image(up)
        if err:
            return err
    ex.name, ex.muscle_group = name, group
    ex.equipment = form.get("equipment", "").strip()[:40] or "Bodyweight"
    ex.instructions = form.get("instructions", "").strip()[:2000] or None
    ex.link_url = link
    main = [r for r in form.getlist("main") if r in BM.REGIONS]
    ex.main_muscles = ",".join(main) or None
    ex.other_muscles = ",".join(r for r in form.getlist("other") if r in BM.REGIONS and r not in main) or None
    ex.difficulty = form.get("difficulty") if form.get("difficulty") in ("Beginner", "Intermediate", "Advanced") else None
    if owner_id is not None:  # custom exercise: reuse the closest built-in illustration (user can pick one)
        choice = form.get("art", None)
        if choice is not None:
            ex.art = choice if choice and FG.has(choice) else FG.suggest_art(name, group, ex.equipment)
        elif not ex.art:
            ex.art = FG.suggest_art(name, group, ex.equipment)
    ex.summary = form.get("summary", "").strip()[:300] or None
    ex.tips = "\n".join([t.strip()[:160] for t in form.get("tips", "").splitlines() if t.strip()][:6]) or None
    if new_image or remove:
        delete_image(ex.image)
        ex.image = new_image
    return None


def clear_builtin_photos(dry_run=False):
    """Remove uploaded photos from BUILT-IN exercises that have a drawn illustration, so the illustration shows.
    Custom exercises, their photos, how-to links and all workout data are never touched. Returns how many were affected."""
    from . import figure as FG
    rows = [e for e in Exercise.query.filter(Exercise.user_id.is_(None), Exercise.image.isnot(None)).all() if e.art and FG.has(e.art)]
    if not dry_run and rows:
        files = [e.image for e in rows]
        for e in rows:
            e.image = None
        db.session.commit()
        for f in files:
            delete_image(f)
    return len(rows)
