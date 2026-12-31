# CHESS: @chessclipsforall

## PICTURE QUALITY AND PACE (every channel)
Graham asked for this on Dec 31, 2026: better quality, with more on screen to keep people watching.
- A new shot, angle or punch-in about every second, never more than 1.25 seconds on one shot. A 15-second video needs 13 or more shots.
- Physics runs at 60 fps and uses `camera()` in physics_short.py: close-ups, a follow shot on the action, a slow-motion hit, then a wide view for the answer. The short wait for the answer still needs camera moves.
- Real footage: choose 720p or better, 1080p when there is one. Skip a clip under 720p unless the story is much stronger than the rest, and say so in the report. Never upscale a clip to 60 fps or invent detail.
- Coast Guard shots over 1.25 seconds are cut in two by make_short.py. Still choose different moments yourself; a punch-in is the backup.
- More cuts must not make it confusing: the ball, person or move being talked about is always on screen.

1. PICK THE STORY
- One tense story with one clever idea people can follow: a queen given away as bait, a champion missing checkmate in one, a king hunted across the board, a trap that wins in a few moves.
- It must have a twist, a moment you wait for, and something to guess in the comments. No chess knowledge needed.
- Mix it up: a real famous game one day, a made-up story around a real trick the next.
- Real games: confirm the players, year, moves and facts with two reliable sources, and list them. Use neutral wording about living players. Never state cheating as fact.
- Made-up stories: use "this old man" or "this player", never a real name, and put "A dramatized story. The chess position and every move are real and legal." in the description.
- Check the position and every move with python-chess. Checkmate must really be checkmate. Only say "the only legal move" if the program confirms it.

2. LAYOUT (the look I called perfect, plus the board I asked for)
- TOP HALF: a clear 2D board so people can track the game. Show whose pieces are whose. Every move slides across the board exactly when the voice says it. Highlight the square moved from and to. Use arrows for threats, red for danger, yellow for the pieces that matter, and a short label like "ROOK TAKES QUEEN".
- BOTTOM HALF: fast-changing cinematic shots that jump a lot: a thinking face, a hand moving a piece, a close-up, the king falling. Mix in 3D chess shots showing the same move as the board.
- A new shot every 1 to 1.5 seconds, about 18 to 25 shots. Quick zoom-blur between them. One screen shake, on the checkmate.
- The board, the voice, the captions and the shot below must all show the same move at the same time.

3. FOOTAGE
- Download real clips yourself from Mixkit (only pages that say Free License) or Wikimedia Commons (public domain, CC0 or CC BY). Use clips that look like the same scene.
- Never use tournament broadcasts, chess.com or other creators' videos.
- Watch the clips first and write around what really happens in them. Use different clips and people from the last few videos.
- If you can't download clips, use only 3D shots below the board. Never skip chess for this reason.

4. SCRIPT (20 to 32 seconds, 60 to 85 words, short simple sentences)
- Line 1 starts in the middle of the danger: "This old man was one move away from getting checkmated, so he did something that made no sense."
- Then: the confident move, why it looks crazy, the thing his opponent missed, the payoff.
- After the checkmate, replay the key moves quickly on the board, numbered.
- End on a question to think about: "So be honest. Would you have seen it?" Finish on the starting position so it loops.

5. SOUND AND CAPTIONS
- Kokoro "am_michael" at about 1.13 speed. Listen for "rook" and "knight" in the transcript check: if they come out wrong, reword the line.
- One real CC0 track, with the drop landing on the checkmate. One impact at most.
- Bold white capitals, 2 to 4 words at a time, black outline, key words in color. Never cover a face or the square that matters.

6. TOOLS
- tools/chess-cinema/scripts/board.py makes the board-plus-clips layout and real.py, cinema.py and scene.html make the 3D shots (needs `npm i three`, THREE set to node_modules/three, CLIPS set to the clip folder). The story is written inside board.py: copy the file and replace the position, moves, lines, shots and board events. `stills` first, then `render 0/2` and `render 1/2`, then `finish`.
- tools/chess-shorts is the backup (animated board and cartoon kings).
