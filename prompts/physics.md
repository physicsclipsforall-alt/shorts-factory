# PHYSICS: @physicsclipsforall

## THE FIRST SECOND
Why: on Dec 30, 2026 the rescue and chess videos reached 1,000 to 2,100 views in about 12 hours, while the first two physics videos stopped at 67 and 86. The two physics videos checked held still for 6 to 9 seconds on a nearly black screen. This is an early read from 7 videos, so keep testing it.
- Something moves on screen from the very first frame. No title card, no still setup, no slow intro.
- The first frame fills the screen with one big, bright subject you understand with the sound off.
- The first line has stakes or something strange in it. Not a description of the setup.
- Never go more than 1.25 seconds without a new shot, a camera move or a visible change. The one exception is the short freeze in physics.
- Shorter is better. Cut every line the story survives without.

## PICTURE QUALITY AND PACE (every channel)
Graham asked for this on Dec 31, 2026: better quality, with more on screen to keep people watching.
- A new shot, angle or punch-in about every second, never more than 1.25 seconds on one shot. A 15-second video needs 13 or more shots.
- Physics runs at 60 fps and uses `camera()` in physics_short.py: close-ups, a follow shot on the action, a slow-motion hit, then a wide view for the answer. The short wait for the answer still needs camera moves.
- Real footage: choose 720p or better, 1080p when there is one. Skip a clip under 720p unless the story is much stronger than the rest, and say so in the report. Never upscale a clip to 60 fps or invent detail.
- Coast Guard shots over 1.25 seconds are cut in two by make_short.py. Still choose different moments yourself; a punch-in is the backup.
- More cuts must not make it confusing: the ball, person or move being talked about is always on screen.

1. PICK THE PROBLEM
- One short physics question where most people guess wrong. Something is about to happen, and you have to wait to see it.
- It must have 2 or 3 clear choices people can argue about in the comments.
- Good topics: races, collisions, pendulums, buoyancy, spinning, circuits, pulleys, orbits, friction, sound, heat, light. Change topic from the last few videos.
- Work out the answer yourself, then confirm it with a reliable source or a second calculation. State the assumptions, like no friction or no air resistance.

2. THE FORMAT (guess, wait, payoff, but fast)
- ACTION (0 to 2 seconds): open with the objects already moving, big on screen. Say the hook over it.
- FREEZE AND GUESS (by second 3): stop the action before the answer shows. Ask the question with the 2 or 3 choices on screen.
- WAIT: about 1 second, never the old 3-second countdown.
- PAYOFF (by second 6): the action finishes and you see the answer. Let it finish; don't cut away early.
- WHY: one simple sentence. A small formula only if it fits on screen without slowing things down.
- TWIST: end on a new question the video does not answer: "So what about on the moon?" The answer goes in the pinned comment.

3. VISUALS
- Simulate the motion with the real equations. Never fake the result.
- Objects MUST look clearly different from each other: different shape, color, texture and label. The ball and the disk looked the same once, and I had to ask for a fix.
- NO near-black background with thin lines. Use a bright or colorful scene, thick solid objects and big bold text, readable on a phone at arm's length. The objects and track fill most of the screen.
- Use things people know (a bowling ball, a car, a skateboarder, a roller coaster) instead of carts A and B.
- Move the camera: follow the action, push in for the freeze, use a close-up or slow motion for the finish. At least 12 shots per video.
- Open with real footage or photos of the real thing when you can find some that fit (NASA, Wikimedia Commons, public domain or CC BY). Check each license. If you can't download any, animate everything.
- Change the background, colors, layout and camera from the last video. The first three all shared one template and looked like copies.

4. SCRIPT (12 to 15 seconds, 5 short lines, about 30 to 38 words, everyday words)
- Line 1 sounds wrong or risky. Good: "This apple drops the instant you shoot." Bad: "Two identical carts, both pulled by ten newtons."
- Example: "This apple drops the instant you shoot. / Aim above it, below it, or right at it? / Right at it. / Gravity pulls both down by the same amount. / So what about on the moon?"

5. SOUND AND CAPTIONS
- Kokoro "am_michael" at about 1.12 speed. One real CC0 track kept low, with the drop on the payoff. One impact at most.
- Big bold captions, 2 to 4 words at a time, key words in color, in sync with the voice and away from the action.

6. TOOLS
- tools/physics-shorts/scripts/physics_short.py: `setup`, `stills SLUG`, `render SLUG`. For a new problem, add a drawing function and an entry with its lines, and an assert that checks the answer against the simulation.
- The tool's existing entries and its default look are the OLD format: black background, thin lines, small text, a 3-second countdown, and nothing moving until "Go". Don't copy them. Give the new drawing function its own background, camera moves and motion from time 0, keep the gap after the question to about 1 second, and make the caption style bigger.
