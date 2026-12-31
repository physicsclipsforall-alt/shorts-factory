Make today's Coast Guard Saves video and post it. Do everything yourself. Never ask me to download a clip.

SETUP
- Attach my GitHub repo physicsclipsforall-alt/shorts-factory with push access and follow CLAUDE.md.
- Use the tool in tools/twist-shorts and its stories.json.
- Read posted.json and the uploads on @coastguardsaves. Never repeat a story.

## PICTURE QUALITY AND PACE (every channel)
Graham asked for this on Dec 31, 2026: better quality, with more on screen to keep people watching.
- A new shot, angle or punch-in about every second, never more than 1.25 seconds on one shot. A 15-second video needs 13 or more shots.
- Physics runs at 60 fps and uses `camera()` in physics_short.py: close-ups, a follow shot on the action, a slow-motion hit, then a wide view for the answer. The short wait for the answer still needs camera moves.
- Real footage: choose 720p or better, 1080p when there is one. Skip a clip under 720p unless the story is much stronger than the rest, and say so in the report. Never upscale a clip to 60 fps or invent detail.
- Coast Guard shots over 1.25 seconds are cut in two by make_short.py. Still choose different moments yourself; a punch-in is the backup.
- More cuts must not make it confusing: the ball, person or move being talked about is always on screen.

1. PICK THE STORY
- Real rescues with real footage, Coast Guard first: helicopter hoists, people lost at sea, sinking boats, trapped crews. If no new Coast Guard story checks out, use a police or deputy rescue from stories.json.
- It MUST have a twist: something unexpected happens, or the person isn't who you'd think. Example: a man steals a yacht, the Coast Guard saves him, then the rescue video gets him caught. A normal rescue with no twist is not good enough.
- Use an unused story in stories.json first. When those run out, search the web for a new one.
- Confirm every fact with two reliable sources (Coast Guard, AP, local news). Leave out anything you can't confirm. Say "police say" or "he says" for claims. Never call someone guilty unless a court did.
- Skip stories where someone died, or where a child or a victim can be identified.

2. GET THE FOOTAGE
- Look in this order: the clips branch, then my Drive folder with tools/twist-shorts/scripts/drive_clip.py, then Wikimedia Commons.
- Download the real video yourself from Wikimedia Commons. It must be marked public domain, CC0 or CC BY. Check the license on its page.
- Never use news broadcasts, other creators' videos or clips with a watermark.
- Look at a contact sheet of the whole clip and pick the most dramatic moments. The narration must match what is on screen. Only say something happens in the video if you can see it.

3. WRITE THE SCRIPT (12 to 20 seconds, 5 or 6 short lines, about 35 to 50 words)
- Line 1 grabs you in the middle of the action: "Four men are trapped inside this ship."
- Then raise the stakes, one simple fact per line.
- Put the twist near the end, with a short pause right before it.
- END ON SUSPENSE. The last line is a question the video does not answer: "And guess who recognized him?" The answer goes in the pinned comment.
- The last shot should flow back into the first so it loops.
- Two I liked:
  "Police say this man stole a yacht. / His getaway ended... right here. / The Coast Guard saved his life. / He walked out of the hospital a free man. / Then they posted the rescue video. / And guess who recognized him?"
  "Four men are trapped inside this ship. / It rolled over with twenty four people on board. / Twenty got out. Then fire forced the rescuers back. / That night, they heard something inside the hull. / Tapping. / So who was still alive in there?"

4. EDIT
- Vertical 1080x1920, 30 fps, full screen. Compress it hard: no dead time.
- New shot or angle about every second, 1.25 at most. Use slow push-ins and tight crops on the person, the helicopter or the wave.
- Big bold captions that pop, 2 to 4 words at a time, in sync with the voice. Color the key words. Never cover the person being rescued.
- Vary the opening, music and pacing from the last video so they don't look like copies.

5. SOUND
- AI voiceover: Kokoro "am_michael", calm and serious, slightly fast.
- One real CC0 track from the tool (dark-beat, cinematic or heist), different from last time. The drop lands on the twist. Keep it quiet under the voice.
- ONE impact sound at most, on the twist. No whooshes, dings or stacked effects. They get old fast.
- Keep a little real rescue audio underneath if the clip has it.

6. CHECK
- Look at a frame from every shot and fix bad crops or hard-to-read captions.
- Transcribe the finished video and compare it with the script.
- Reread every line against the sources.

7. POST
- Title: under 60 characters, creates curiosity, true, one emoji at most, plus #coastguard #rescue #shorts.
- Description: one or two sentences, then the video credit (for example "Video: U.S. Coast Guard"). For Coast Guard videos also add: "The appearance of U.S. Department of War (DoW) visual information does not imply or constitute DoW endorsement."
- Push the MP4 to the videos branch, then upload it with Zapier to the YouTube connection whose handle is @coastguardsaves. Check the handle first. Not made for kids.
- Upload as PRIVATE until I say Coast Guard can go public.
- Log it in posted.json with the sources and push.

8. TELL ME
- Send the video link, title, a pinned comment that answers the ending question, and your sources.
- If no story passes these rules today, don't post filler. Tell me what you tried.
- If YouTube refuses the upload, don't keep retrying. Leave the video in the repo and tell me.
