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

# name: (difficulty, primary muscles, secondary muscles, what it is / why pick it, form cues separated by |)
META = {
 "Barbell Bench Press": ("Intermediate", "chest", "shoulders,triceps", "The classic horizontal press. Best for building chest strength and size with heavy loads.", "Pull your shoulder blades together and keep them there|Feet planted, slight arch, bar touches mid-chest|Press up and slightly back over your shoulders"),
 "Incline Dumbbell Press": ("Beginner", "chest", "shoulders,triceps", "A press on an incline bench that emphasises the upper chest and lets each arm work independently.", "Bench at about 30 degrees, higher tilts shift work to the shoulders|Lower until your elbows are just below the bench|Don't clank the dumbbells together at the top"),
 "Cable Fly": ("Beginner", "chest", "shoulders", "An isolation move that keeps constant tension on the chest. Great after pressing to finish the muscle off.", "Keep a soft bend in your elbows throughout|Think about hugging a tree, not pressing|Control the stretch, don't let the weight yank your arms back"),
 "Push-Up": ("Beginner", "chest", "shoulders,triceps,abs", "A bodyweight press you can do anywhere. Trains the chest, arms and core together.", "Squeeze glutes and abs so your body stays in one line|Elbows about 45 degrees from your body, not flared wide|Chest to the floor, then push the floor away"),
 "Chest Dip": ("Advanced", "chest,triceps", "shoulders", "A demanding bodyweight press that loads the lower chest and triceps. Add weight once bodyweight gets easy.", "Lean your torso forward to bring the chest in|Lower until you feel a stretch in the chest, not pain in the shoulder|Skip it if dips bother your shoulders"),
 "Deadlift": ("Advanced", "glutes,hamstrings,lower_back", "traps,lats,quads,forearms", "The ultimate full-posterior lift. Builds raw strength through the whole back of the body.", "Bar over mid-foot, shoulders just in front of the bar|Brace hard and keep your back flat, push the floor away|Lock out with glutes, don't lean back"),
 "Pull-Up": ("Intermediate", "lats", "biceps,mid_back,forearms", "The best bodyweight back builder. Pulls your chin over the bar using the lats.", "Start from a full hang with shoulders pulled down|Drive your elbows toward your hips|Use a band or assisted machine if you can't do 5 yet"),
 "Barbell Row": ("Intermediate", "lats,mid_back", "biceps,rear_delts,lower_back", "A heavy horizontal pull for back thickness.", "Hinge until your torso is about 45 degrees and hold it still|Pull the bar to your lower ribs|Don't jerk with your hips"),
 "Lat Pulldown": ("Beginner", "lats", "biceps,mid_back", "A machine version of the pull-up. Easy to load and perfect for building up to pull-ups.", "Pull the bar to your upper chest, not behind your neck|Lean back only slightly|Squeeze your shoulder blades down and together"),
 "Seated Cable Row": ("Beginner", "mid_back,lats", "biceps,rear_delts", "A controlled row that targets the mid-back with steady tension.", "Sit tall, don't rock your torso|Pull the handle to your belly button|Pause and squeeze before letting it return"),
 "One-Arm Dumbbell Row": ("Beginner", "lats", "mid_back,biceps,rear_delts", "A simple unilateral row that fixes left-right strength gaps.", "Keep your back flat and your hips square|Pull the dumbbell toward your hip, not your shoulder|Lower fully for a stretch in the lat"),
 "Overhead Press": ("Intermediate", "shoulders", "triceps,traps,chest", "The standard strength builder for the shoulders. Press a barbell from your collarbone to overhead.", "Squeeze glutes and abs so your back doesn't arch|Move your head back, then through as the bar passes|Finish with the bar over your mid-foot"),
 "Dumbbell Lateral Raise": ("Beginner", "shoulders", "traps", "An isolation lift for wider-looking shoulders.", "Lead with your elbows, not your hands|Stop at shoulder height|Go lighter than you think, momentum ruins it"),
 "Face Pull": ("Beginner", "rear_delts", "traps,mid_back", "A rope pull for the rear shoulders and upper back. Great for posture and shoulder health.", "Pull toward your forehead with elbows high|Rotate your hands outward at the end|Keep the weight light and the reps clean"),
 "Arnold Press": ("Intermediate", "shoulders", "triceps,traps", "A rotating dumbbell press that works the shoulder through a longer range.", "Start with palms facing you, rotate as you press|Don't flare your ribs at the top|Lower slowly back to the starting position"),
 "Barbell Curl": ("Beginner", "biceps", "forearms", "The standard mass builder for the biceps.", "Keep elbows pinned to your sides|Don't swing your torso|Lower slowly, the way down counts"),
 "Dumbbell Hammer Curl": ("Beginner", "biceps,forearms", "", "A neutral-grip curl that adds thickness to the arm and builds forearm strength.", "Palms face each other the whole time|Keep your wrists straight|Alternate arms or curl both together"),
 "Incline Dumbbell Curl": ("Intermediate", "biceps", "forearms", "Curling from a reclined bench gives the biceps a deep stretch.", "Let your arms hang straight down at the start|Don't let your shoulders roll forward|Use lighter weights than standing curls"),
 "Triceps Pushdown": ("Beginner", "triceps", "", "The go-to cable move for triceps definition.", "Pin your elbows to your sides|Extend fully and squeeze at the bottom|Don't lean over the bar to cheat"),
 "Skull Crusher": ("Intermediate", "triceps", "shoulders", "A lying extension that hits the long head of the triceps hard.", "Keep your upper arms still and vertical|Lower the bar just behind your forehead|Use an EZ-bar if straight bars hurt your wrists"),
 "Overhead Triceps Extension": ("Beginner", "triceps", "", "Stretches the long head of the triceps for growth.", "Keep your elbows pointing forward, not flared|Lower behind your head until you feel a stretch|Brace your core, don't arch your back"),
 "Close-Grip Bench Press": ("Intermediate", "triceps,chest", "shoulders", "A bench press variation that shifts load to the triceps so you can lift heavy.", "Hands about shoulder-width, not narrower|Keep elbows tucked close to your sides|Touch the lower chest each rep"),
 "Back Squat": ("Intermediate", "quads,glutes", "hamstrings,lower_back,abs", "The king of leg exercises. Builds thighs, glutes and total-body strength.", "Brace your core before you descend|Knees track over your toes|Go as deep as you can with a flat back"),
 "Front Squat": ("Advanced", "quads", "glutes,abs,lower_back", "A squat with the bar in front. Keeps you upright and hits the quads harder.", "Elbows high so the bar stays on your shoulders|Keep your torso as vertical as possible|Work on wrist and ankle mobility if it feels awkward"),
 "Leg Press": ("Beginner", "quads,glutes", "hamstrings,calves", "A machine press for the legs. Easy to learn and very safe to load heavy.", "Feet shoulder-width, lower until knees reach about 90 degrees|Don't let your lower back round off the seat|Never lock your knees hard at the top"),
 "Romanian Deadlift": ("Intermediate", "hamstrings,glutes", "lower_back,forearms", "A hip hinge that builds strong hamstrings and glutes.", "Push your hips back, keep a soft knee bend|The bar stays close to your legs|Stop when you feel a strong hamstring stretch"),
 "Walking Lunge": ("Beginner", "quads,glutes", "hamstrings,calves", "A moving lunge that builds legs and balance together.", "Take a long enough step that both knees reach 90 degrees|Keep your torso upright|Drive through the front heel"),
 "Leg Extension": ("Beginner", "quads", "", "An isolation move for the front of the thigh.", "Squeeze your quads hard at the top|Lower slowly, don't drop the weight|Keep your hips down on the seat"),
 "Lying Leg Curl": ("Beginner", "hamstrings", "calves", "An isolation move for the back of the thigh.", "Keep your hips pressed into the pad|Curl all the way, then lower for 2 to 3 seconds|Don't let your hips lift to cheat"),
 "Hip Thrust": ("Intermediate", "glutes", "hamstrings,quads", "The best direct glute builder. Great for size and for power in sprints and jumps.", "Chin tucked, ribs down, don't over-arch your back|Shins vertical at the top|Pause and squeeze for one second"),
 "Glute Bridge": ("Beginner", "glutes", "hamstrings,abs", "A floor version of the hip thrust. Perfect for beginners and warm-ups.", "Heels close to your hips, feet flat|Drive through your heels|Stop when your body is a straight line, don't overextend"),
 "Bulgarian Split Squat": ("Intermediate", "quads,glutes", "hamstrings,calves", "A single-leg squat with the rear foot elevated. Tough, but builds legs and balance.", "Lean slightly forward to bias the glutes, stay upright for quads|Front foot far enough that your knee stays happy|Start with bodyweight to find your balance"),
 "Cable Kickback": ("Beginner", "glutes", "hamstrings", "An isolation move for the glutes using a cable and ankle strap.", "Keep your hips square, don't twist|Squeeze at the top without arching your back|Control the return"),
 "Plank": ("Beginner", "abs", "obliques,shoulders,glutes", "A core hold that teaches you to brace. Log the hold time in seconds as reps.", "Squeeze glutes and quads, ribs pulled down|Don't let your hips sag or pike|Stop the set when your form breaks"),
 "Hanging Leg Raise": ("Advanced", "abs", "obliques,forearms", "A hard core exercise that trains the lower abs and grip.", "Avoid swinging, tuck your pelvis up at the top|Bend your knees to make it easier|Lower slowly under control"),
 "Cable Crunch": ("Beginner", "abs", "obliques", "A weighted crunch so you can progress your abs like any other muscle.", "Curl your ribs toward your hips, don't pull with your arms|Keep your hips still|Exhale hard at the bottom"),
 "Russian Twist": ("Intermediate", "obliques,abs", "", "A rotation exercise for the sides of the core.", "Keep your chest tall, lean back only slightly|Rotate your ribcage, not just your arms|Hold a weight once bodyweight is easy"),
 "Standing Calf Raise": ("Beginner", "calves", "", "The main calf builder. Works the big gastrocnemius muscle.", "Go all the way up and all the way down|Pause at the top for a second|Keep your knees almost straight"),
 "Seated Calf Raise": ("Beginner", "calves", "", "Bent-knee calf raise that targets the deeper soleus muscle.", "Slow, full range of motion|Pause at the stretch|Use a heavy weight, calves handle it"),
 "Donkey Calf Raise": ("Intermediate", "calves", "", "A classic old-school calf exercise with a deep stretch.", "Bend at the hips, keep your legs straight|Full stretch at the bottom, high on your toes at the top|Slow and controlled beats heavy and bouncy"),
 "Clean and Press": ("Advanced", "quads,glutes,shoulders,traps", "hamstrings,lower_back,triceps,abs", "A full-body power lift. Pull the bar to your shoulders, then press overhead.", "Learn it with light weight or a coach first|Explode with your legs and hips, not your arms|Catch the bar on your shoulders with elbows high"),
 "Kettlebell Swing": ("Intermediate", "glutes,hamstrings", "lower_back,shoulders,abs,forearms", "An explosive hip hinge that builds power and conditioning.", "It's a hip snap, not a squat or a front raise|Let the bell float to chest height|Keep your back flat and brace at the top"),
 "Burpee": ("Intermediate", "quads,chest,abs", "shoulders,triceps,glutes", "A full-body conditioning move. Push-up, jump, repeat.", "Land softly, keep your core tight|Move smoothly rather than as fast as possible|Step back instead of jumping if you need to scale it"),
 "Farmer's Carry": ("Beginner", "forearms,traps", "abs,obliques,glutes", "Walk with heavy weights in each hand. Builds grip, core and posture.", "Stand tall, shoulders back and down|Take short, quick steps|Don't lean to one side"),
 "Thruster": ("Advanced", "quads,shoulders", "glutes,triceps,abs", "A front squat flowing straight into an overhead press. Brutal conditioning and strength.", "Use the momentum from the squat to drive the press|Keep your elbows up in the bottom position|Lock out fully overhead each rep"),
}

EXERCISES += [
 ('Dumbbell Bench Press', 'Chest', 'Dumbbell', 'Lie on a flat bench with a dumbbell in each hand. Lower them to chest level, then press up until your arms are straight.'),
 ('Incline Barbell Bench Press', 'Chest', 'Barbell', 'Lie on a bench set to about 30 degrees. Lower the bar to your upper chest and press it back up.'),
 ('Machine Chest Press', 'Chest', 'Machine', 'Sit with your back against the pad and the handles at chest height. Press the handles forward until your arms are straight, then return slowly.'),
 ('Dumbbell Fly', 'Chest', 'Dumbbell', 'Lie on a flat bench with dumbbells above your chest. With a slight elbow bend, open your arms wide, then bring them back together.'),
 ('Chin-Up', 'Back', 'Bodyweight', 'Hang from a bar with an underhand, shoulder-width grip. Pull until your chin clears the bar, then lower with control.'),
 ('T-Bar Row', 'Back', 'Barbell', 'Straddle the bar, hinge forward with a flat back, and row the handle to your chest. Lower it under control.'),
 ('Chest-Supported Row', 'Back', 'Machine', 'Rest your chest on the pad, grab the handles, and pull your elbows back. Pause, then return slowly.'),
 ('Back Extension', 'Back', 'Bodyweight', 'Set the pad at hip level and lock your feet. Hinge forward at the hips, then raise your torso until your body is in a straight line.'),
 ('Dumbbell Shoulder Press', 'Shoulders', 'Dumbbell', 'Sit with back support and dumbbells at shoulder height. Press them overhead until your arms are straight, then lower slowly.'),
 ('Front Raise', 'Shoulders', 'Dumbbell', 'Stand tall with dumbbells at your thighs. Raise your arms to shoulder height in front of you, then lower slowly.'),
 ('Rear Delt Fly', 'Shoulders', 'Dumbbell', 'Hinge forward with a flat back and dumbbells hanging. Raise your arms out to the sides, squeeze, and lower.'),
 ('Upright Row', 'Shoulders', 'Barbell', 'Hold a bar at your thighs with a shoulder-width grip. Pull it up along your body until your elbows reach shoulder height, then lower.'),
 ('Dumbbell Shrug', 'Shoulders', 'Dumbbell', 'Stand tall holding dumbbells at your sides. Lift your shoulders straight up toward your ears, pause, and lower.'),
 ('Preacher Curl', 'Biceps', 'EZ-bar', 'Rest your upper arms on the preacher pad. Curl the bar up, then lower until your arms are almost straight.'),
 ('Cable Curl', 'Biceps', 'Cable', 'Stand facing a low cable with a straight or EZ bar. Curl the handle up to your shoulders, then lower under control.'),
 ('Bench Dip', 'Triceps', 'Bodyweight', 'Sit on a bench with your hands beside your hips. Slide forward, lower your body by bending your elbows, then press back up.'),
 ('Triceps Kickback', 'Triceps', 'Dumbbell', 'Hinge forward with your upper arm parallel to the floor. Straighten your elbow to push the dumbbell back, then return.'),
 ('Diamond Push-Up', 'Triceps', 'Bodyweight', 'Make a diamond with your thumbs and index fingers under your chest. Lower your chest to your hands, then push back up.'),
 ('Goblet Squat', 'Legs', 'Dumbbell', 'Hold a dumbbell at your chest. Squat down between your knees, keeping your chest tall, then stand up.'),
 ('Hack Squat', 'Legs', 'Machine', 'Stand on the platform with your back against the pad. Lower until your thighs are parallel or lower, then drive back up.'),
 ('Step-Up', 'Legs', 'Dumbbell', 'Place one foot on a box. Drive through that heel to stand on top, then lower back down. Finish all reps, then switch legs.'),
 ('Reverse Lunge', 'Legs', 'Dumbbell', 'Step one foot back and lower until both knees are bent about 90 degrees. Push through your front foot to return.'),
 ('Seated Leg Curl', 'Legs', 'Machine', 'Sit with the pad above your heels. Curl your legs down and back, squeeze, then return slowly.'),
 ('Sumo Deadlift', 'Legs', 'Barbell', 'Stand with a wide stance and toes out. Grip the bar between your legs, keep your chest up, and stand by pushing the floor apart.'),
 ('Good Morning', 'Legs', 'Barbell', 'Put a bar on your upper back. Hinge at the hips with soft knees until your torso is almost parallel to the floor, then stand up.'),
 ('Cable Pull-Through', 'Glutes', 'Cable', 'Face away from a low cable with the rope between your legs. Hinge back, then drive your hips forward to stand tall.'),
 ('Donkey Kick', 'Glutes', 'Bodyweight', 'Start on hands and knees. Keeping your knee bent, push one foot up toward the ceiling, squeeze, and lower.'),
 ('Crunch', 'Abs', 'Bodyweight', 'Lie on your back with your knees bent. Curl your shoulders off the floor toward your knees, then lower slowly.'),
 ('Sit-Up', 'Abs', 'Bodyweight', 'Lie on your back with your feet planted. Curl all the way up to sitting, then lower yourself slowly.'),
 ('Bicycle Crunch', 'Abs', 'Bodyweight', 'Lie on your back with your hands behind your head. Bring one knee toward the opposite elbow while straightening the other leg, then switch sides.'),
 ('Mountain Climber', 'Abs', 'Bodyweight', 'Start in a high plank. Drive one knee toward your chest, then switch legs quickly.'),
 ('Ab Wheel Rollout', 'Abs', 'Ab wheel', 'Kneel holding an ab wheel. Roll forward as far as you can with a straight body, then pull back to the start.'),
 ('Lying Leg Raise', 'Abs', 'Bodyweight', 'Lie on your back with your legs straight. Raise them to vertical, then lower slowly without touching the floor.'),
 ('Single-Leg Calf Raise', 'Calves', 'Dumbbell', 'Stand on one leg, holding a dumbbell and a wall for balance. Rise onto your toes, pause, and lower fully. Switch legs.'),
 ('Box Jump', 'Full body', 'Box', 'Stand in front of a box. Swing your arms, jump onto the box landing softly, stand up tall, then step down.'),
]
META.update({
 'Dumbbell Bench Press': ('Beginner', 'chest', 'shoulders,triceps', 'A bench press with dumbbells. Each arm works on its own and the range of motion is longer.', 'Lower until your elbows are just below the bench|Keep your wrists stacked over your elbows|Press the dumbbells up and slightly together'),
 'Incline Barbell Bench Press': ('Intermediate', 'chest', 'shoulders,triceps', 'A barbell press on an incline that shifts more work to the upper chest.', 'Keep the bench at 30 degrees or lower to stay chest-focused|Shoulder blades pinched back and down|Bar touches your upper chest, not your neck'),
 'Machine Chest Press': ('Beginner', 'chest', 'shoulders,triceps', 'A guided press that is easy to learn and safe to push hard.', "Set the seat so the handles line up with mid-chest|Keep your back flat against the pad|Don't lock your elbows hard at the end"),
 'Dumbbell Fly': ('Intermediate', 'chest', 'shoulders', 'An isolation move that stretches and squeezes the chest.', 'Keep the same soft elbow bend the whole way|Lower until you feel a stretch, not a strain|Use lighter weights than you use for presses'),
 'Chin-Up': ('Intermediate', 'lats,biceps', 'mid_back,forearms', 'A pull-up with palms facing you. A bit easier than the overhand version and great for biceps.', 'Start each rep from a full hang|Lead with your chest, not your chin|Lower for 2 to 3 seconds'),
 'T-Bar Row': ('Intermediate', 'mid_back,lats', 'biceps,rear_delts,lower_back', 'A heavy row that builds a thick back.', "Keep your chest up and your back flat|Pull your elbows back, not just your hands|Don't jerk the weight with your hips"),
 'Chest-Supported Row': ('Beginner', 'mid_back,lats', 'biceps,rear_delts', 'A row where the pad takes the strain off your lower back, so you can focus on the muscles.', "Keep your chest on the pad the whole set|Squeeze your shoulder blades together at the end|Control the return, don't let the weight pull you"),
 'Back Extension': ('Beginner', 'lower_back,glutes', 'hamstrings', 'Strengthens the lower back and glutes. Great for posture.', "Stop at a straight line, don't over-arch|Squeeze your glutes at the top|Hold a plate to your chest to make it harder"),
 'Dumbbell Shoulder Press': ('Beginner', 'shoulders', 'triceps,traps', 'The easiest way to learn overhead pressing. Dumbbells let each arm move naturally.', "Keep your ribs down, don't arch your back|Press slightly inward at the top|Lower until your elbows are at about 90 degrees"),
 'Front Raise': ('Beginner', 'shoulders', 'chest', 'An isolation move for the front of the shoulders.', "Stop at shoulder height|Don't swing your torso|Keep a slight bend in your elbows"),
 'Rear Delt Fly': ('Beginner', 'rear_delts', 'mid_back,traps', 'Targets the often-neglected rear shoulders. Good for posture and shoulder health.', 'Use light weights and move slowly|Lead with your elbows|Keep your neck relaxed'),
 'Upright Row': ('Intermediate', 'shoulders,traps', 'biceps', 'A vertical pull for shoulders and traps.', 'Stop when your elbows reach shoulder height|Use a wider grip if your wrists or shoulders complain|Keep the bar close to your body'),
 'Dumbbell Shrug': ('Beginner', 'traps', 'forearms', 'A simple trap builder. You can go heavy on this one.', "Lift straight up, don't roll your shoulders|Pause for a second at the top|Keep your arms straight and relaxed"),
 'Preacher Curl': ('Intermediate', 'biceps', 'forearms', 'A curl that stops you from swinging, so the biceps do all the work.', "Keep your armpits against the top of the pad|Don't fully lock out at the bottom|Lower slowly"),
 'Cable Curl': ('Beginner', 'biceps', 'forearms', 'Constant tension from the cable keeps the biceps working all the way through.', "Keep your elbows by your sides|Don't lean back to cheat|Squeeze at the top"),
 'Bench Dip': ('Beginner', 'triceps', 'chest,shoulders', 'A bodyweight triceps exercise using a bench. Easy to scale.', 'Keep your back close to the bench|Lower until your elbows are about 90 degrees|Bend your knees to make it easier'),
 'Triceps Kickback': ('Beginner', 'triceps', 'rear_delts', 'An isolation move for the back of the arm. Light weight works best.', "Keep your upper arm still and high|Fully straighten your arm at the end|Don't swing the weight"),
 'Diamond Push-Up': ('Intermediate', 'triceps,chest', 'shoulders', 'A push-up variation that loads the triceps harder.', 'Keep your elbows close to your body|Keep your body in a straight line|Drop to your knees if it is too hard'),
 'Goblet Squat': ('Beginner', 'quads,glutes', 'abs,hamstrings', 'The best squat to learn. The weight in front helps you stay upright.', 'Elbows inside your knees at the bottom|Keep your heels down|Chest up, eyes forward'),
 'Hack Squat': ('Intermediate', 'quads', 'glutes,hamstrings', 'A machine squat that hammers the quads with a lot of stability.', "Feet lower on the platform for more quads|Don't let your knees cave in|Keep your lower back on the pad"),
 'Step-Up': ('Beginner', 'quads,glutes', 'hamstrings,calves', 'A simple single-leg exercise for strong legs and balance.', "Push through the heel of the top foot|Don't push off the back foot|Use a box that keeps your knee at about 90 degrees"),
 'Reverse Lunge': ('Beginner', 'quads,glutes', 'hamstrings', 'Easier on the knees than a forward lunge and great for glutes.', 'Take a big enough step back|Keep your torso tall|Most of your weight stays on the front leg'),
 'Seated Leg Curl': ('Beginner', 'hamstrings', 'calves', 'A machine move that isolates the hamstrings.', "Adjust the pad just above your heels|Don't lift your hips off the seat|Control the return"),
 'Sumo Deadlift': ('Intermediate', 'glutes,quads,hamstrings', 'lower_back,traps,forearms', 'A deadlift with a wide stance. Shorter range, more legs and glutes.', 'Push your knees out over your toes|Keep the bar against your legs|Chest up, back flat'),
 'Good Morning': ('Intermediate', 'hamstrings,glutes,lower_back', '', 'A hinge exercise that builds the back of the legs and the lower back.', 'Push your hips back, not down|Keep your back flat and your neck neutral|Start light, this one is humbling'),
 'Cable Pull-Through': ('Beginner', 'glutes', 'hamstrings,lower_back', 'A beginner-friendly hip hinge that teaches you to use your glutes.', "Push your hips back, don't squat|Squeeze your glutes hard at the top|Keep the rope close to your body"),
 'Donkey Kick': ('Beginner', 'glutes', 'hamstrings', 'A simple floor exercise that targets the glutes.', "Keep your hips level, don't twist|Squeeze at the top for a second|Add an ankle weight or band to progress"),
 'Crunch': ('Beginner', 'abs', 'obliques', 'The classic ab exercise. Small movement, big burn.', "Lift with your abs, don't pull on your neck|Keep your lower back on the floor|Exhale as you curl up"),
 'Sit-Up': ('Beginner', 'abs', 'quads', 'A full-range ab exercise that also uses the hip flexors.', "Anchor your feet or bend your knees|Don't yank with your arms|Lower slowly"),
 'Bicycle Crunch': ('Intermediate', 'abs,obliques', '', 'A moving crunch that works the abs and the sides.', 'Rotate your torso, not just your elbows|Slow and controlled beats fast|Keep your lower back pressed down'),
 'Mountain Climber': ('Beginner', 'abs', 'quads,shoulders', 'A core move that also gets your heart rate up.', 'Keep your hips low and your back flat|Hands under shoulders|Speed up only when your form stays clean'),
 'Ab Wheel Rollout': ('Advanced', 'abs', 'shoulders,lats,lower_back', 'A tough core exercise that trains the abs through a long range.', 'Brace your abs and tuck your pelvis|Only roll out as far as you can control|Start with a short range'),
 'Lying Leg Raise': ('Intermediate', 'abs', 'quads', 'Targets the lower abs. Easier than the hanging version.', 'Press your lower back into the floor|Bend your knees to make it easier|Lower for 3 seconds'),
 'Single-Leg Calf Raise': ('Beginner', 'calves', '', 'Trains each calf separately, so weak sides catch up.', 'Full stretch at the bottom|Pause at the top|Stand on a step for more range'),
 'Box Jump': ('Intermediate', 'quads,glutes', 'calves,hamstrings,abs', 'An explosive jump that builds power and speed.', "Land softly with bent knees|Step down, don't jump down|Start with a low box"),
})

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
    from .figure import slug
    builtin = Exercise.query.filter_by(user_id=None).all()
    byart = {e.art: e for e in builtin if e.art}
    byname = {e.name: e for e in builtin}
    for n, g, eq, ins in EXERCISES:
        key = slug(n)
        e = byart.get(key) or byname.get(n)
        if e is None:
            e = Exercise(name=n, muscle_group=g, equipment=eq, instructions=ins)
            db.session.add(e)
        if e.art is None:
            e.art = key  # stable identity, survives an admin renaming the exercise
        m = META.get(n)
        if m and e.main_muscles is None:  # only fill blanks, never overwrite an admin's edits
            e.difficulty, e.main_muscles, e.other_muscles, e.summary, e.tips = m[0], m[1], m[2], m[3], m[4].replace("|", "\n")
    from .figure import suggest_art
    for e in Exercise.query.filter(Exercise.art.is_(None)).all():  # custom exercises (and renamed built-ins) get the closest illustration
        e.art = suggest_art(e.name, e.muscle_group, e.equipment)
    codes = {a.code for a in Achievement.query}
    for c, n, d, i in ACHIEVEMENTS:
        if c not in codes:
            db.session.add(Achievement(code=c, name=n, description=d, icon=i))
    db.session.commit()
