from . import db
from .models import Exercise, Achievement

EXERCISES = [
 ("Barbell Bench Press","Chest","Barbell","Lie on a flat bench, grip just wider than shoulders. Lower the bar to mid-chest, press up until arms are straight."),
 ("Incline Dumbbell Press","Chest","Dumbbell","Set a bench to 30 degrees. Press dumbbells from shoulder level to full extension."),
 ("Cable Fly","Chest","Cable","Stand between cable stacks, arms wide with a slight elbow bend. Bring handles together in front of your chest."),
 ("Push-Up","Chest","Bodyweight","Hands under shoulders, body in a straight line. Lower chest to the floor and press back up."),
 ("Chest Dip","Chest","Bodyweight","Lean forward on parallel bars, lower until shoulders are below elbows, press up."),
 ("Deadlift","Back","Barbell","Bar over mid-foot, flat back. Drive through the floor and stand tall, then lower under control."),
 ("Pull-Up","Back","Bodyweight","Hang from a bar with an overhand grip. Pull until your chin clears the bar, lower fully."),
 ("Barbell Row","Back","Barbell","Hinge to roughly 45 degrees. Row the bar to your lower ribs, keeping your back flat."),
 ("Lat Pulldown","Back","Cable","Grip the bar wide, pull to your upper chest while keeping your torso upright."),
 ("Seated Cable Row","Back","Cable","Sit tall, pull the handle to your waist, squeeze shoulder blades, return slowly."),
 ("One-Arm Dumbbell Row","Back","Dumbbell","Support one hand on a bench. Row the dumbbell to your hip without twisting."),
 ("Overhead Press","Shoulders","Barbell","Bar at collarbone height. Press overhead until locked out, bracing your core."),
 ("Dumbbell Lateral Raise","Shoulders","Dumbbell","Raise dumbbells out to the sides to shoulder height with soft elbows."),
 ("Face Pull","Shoulders","Cable","Rope at head height. Pull toward your face, elbows high, rotating hands outward."),
 ("Arnold Press","Shoulders","Dumbbell","Start palms facing you at chest height. Rotate and press overhead."),
 ("Barbell Curl","Biceps","Barbell","Stand tall, curl the bar to shoulder height without swinging, lower slowly."),
 ("Dumbbell Hammer Curl","Biceps","Dumbbell","Palms facing each other. Curl up, keeping elbows pinned to your sides."),
 ("Incline Dumbbell Curl","Biceps","Dumbbell","Sit back on an incline bench, arms hanging. Curl for a deep stretch at the bottom."),
 ("Triceps Pushdown","Triceps","Cable","Elbows at your sides. Extend your arms fully against the cable, return with control."),
 ("Skull Crusher","Triceps","Barbell","Lie on a bench, lower the bar toward your forehead by bending elbows, extend back up."),
 ("Overhead Triceps Extension","Triceps","Dumbbell","Hold one dumbbell overhead with both hands, lower behind your head, extend."),
 ("Close-Grip Bench Press","Triceps","Barbell","Hands shoulder-width on the bar. Lower to lower chest, elbows tucked, press up."),
 ("Back Squat","Legs","Barbell","Bar on upper back. Sit down between your hips until thighs are parallel or lower, stand up."),
 ("Front Squat","Legs","Barbell","Bar on front delts, elbows high. Squat to depth keeping your torso upright."),
 ("Leg Press","Legs","Machine","Feet shoulder-width on the platform. Lower until knees reach about 90 degrees, press away."),
 ("Romanian Deadlift","Legs","Barbell","Soft knees, push hips back, lower the bar along your legs to mid-shin, drive hips forward."),
 ("Walking Lunge","Legs","Dumbbell","Step forward into a lunge until both knees are bent about 90 degrees, then step through."),
 ("Leg Extension","Legs","Machine","Extend your knees fully against the pad, pause, lower slowly."),
 ("Lying Leg Curl","Legs","Machine","Curl the pad toward your glutes, then lower with control."),
 ("Hip Thrust","Glutes","Barbell","Upper back on a bench, bar over hips. Drive hips up until your torso is level, squeeze glutes."),
 ("Glute Bridge","Glutes","Bodyweight","Lie on your back, feet flat. Lift hips until your body forms a line from shoulders to knees."),
 ("Bulgarian Split Squat","Glutes","Dumbbell","Rear foot on a bench. Lower your back knee toward the floor, drive up through the front heel."),
 ("Cable Kickback","Glutes","Cable","Ankle strap on. Kick one leg back, squeezing the glute at the top."),
 ("Plank","Abs","Bodyweight","Forearms on the floor, body in one line. Hold, bracing your abs. Log hold time in seconds as reps."),
 ("Hanging Leg Raise","Abs","Bodyweight","Hang from a bar and raise straight legs to hip height without swinging."),
 ("Cable Crunch","Abs","Cable","Kneel under a high cable, crunch your ribs toward your hips."),
 ("Russian Twist","Abs","Bodyweight","Sit leaning back, feet up. Rotate your torso side to side."),
 ("Standing Calf Raise","Calves","Machine","Rise onto your toes as high as possible, pause, lower to a full stretch."),
 ("Seated Calf Raise","Calves","Machine","Knees at 90 degrees under the pad. Raise heels fully, lower slowly."),
 ("Donkey Calf Raise","Calves","Bodyweight","Hinge at the hips, hands supported. Raise and lower your heels through a full range."),
 ("Clean and Press","Full body","Barbell","Pull the bar from the floor to your shoulders explosively, then press overhead."),
 ("Kettlebell Swing","Full body","Kettlebell","Hinge and snap your hips to swing the kettlebell to chest height."),
 ("Burpee","Full body","Bodyweight","Drop to a push-up, jump your feet in, then jump up with arms overhead."),
 ("Farmer's Carry","Full body","Dumbbell","Hold heavy dumbbells at your sides and walk tall with short, steady steps."),
 ("Thruster","Full body","Barbell","Front squat into an overhead press in one fluid movement."),
]

ACHIEVEMENTS = [
 ("first_workout","First Workout","You logged your first session.","①"),
 ("w10","10 Workouts","Ten sessions in the books.","⑩"),
 ("w50","50 Workouts","Fifty sessions. This is a habit now.","★"),
 ("first_pr","First Personal Record","You lifted more than your previous best.","▲"),
 ("streak7","7-Day Streak","Trained seven days in a row.","≡"),
 ("consistency","Consistency Champion","Trained 3+ times a week for 4 weeks straight.","♛"),
 ("vol10k","10,000 kg Lifted","Total training volume passed 10,000 kg.","◆"),
 ("goal_getter","Goal Getter","You completed a goal.","◎"),
]


def seed():
    have = {e.name for e in Exercise.query.filter_by(user_id=None)}
    for n, g, eq, ins in EXERCISES:
        if n not in have:
            db.session.add(Exercise(name=n, muscle_group=g, equipment=eq, instructions=ins))
    codes = {a.code for a in Achievement.query}
    for c, n, d, i in ACHIEVEMENTS:
        if c not in codes:
            db.session.add(Achievement(code=c, name=n, description=d, icon=i))
    db.session.commit()
