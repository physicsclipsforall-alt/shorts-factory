---
name: chess-shorts
description: Makes finished vertical chess story Shorts (10-14 seconds, narrated, animated board, reaction kings, looping suspense ending). Use when asked for chess Shorts, a new batch of chess videos, or to run the chess channel.
---
# Chess Shorts
Everything is generated; the user never supplies clips.

## Make videos
1. Work in a fresh folder. `python3 <skill>/scripts/chess_short.py setup` (needs GitHub and pip; about 350 MB).
2. Copy `chess_stories.json` into the folder and replace its entries with the new batch, keeping the same fields. The ten in it are already made: don't repeat them.
3. For each: `check SLUG` (legal moves, mates available), `stills SLUG` (look at the image), `render SLUG`. `all` renders the file. Two at a time is fastest.
4. Read the HEARD line. If a word is slurred, lower `speed` to 1.17.
5. Send the videos with a title and pinned comment for each.

## Story rules
- Real games and true events only. Search the web to confirm the facts and the moves. Leave out anything unconfirmed.
- Living players: neutral wording. Never state cheating as fact unless officially established; include their denial in the pinned comment.
- 5-6 short lines, 10-14 seconds. Line 1 is the hook. The big sacrifice lands by second 4. The last line is a question the video does not answer; the answer goes in `pin`.
- Only ask "which move wins?" when `check` shows the answer is right.
- Vary theme, music, opening line and story type so the channel does not look mass-produced.
- Never use other creators' footage, faces, voices or names as branding.

## Fields
`pgn`, `start` (ply shown first), `flip` (black at bottom), `hit_ply` (move that lands on the music drop), `topple` (piece, line, delay), `theme` wood|green|ice|violet|steel, `music` dark-beat|cinematic|heist.
Per line: `say`, `caps` (fallback captions), `to` (ply reached by the end of the line), `from`/`until` (0-1, when moves play), `gap`, `face` {w,b,focus} with moods smug happy shock sweat angry sad dead think, `circle`/`arrow` (square, or wk/bk), `tag` (yellow label), `at` (seconds), `mark` {ply,text}, `zoom` {king|sq,to}.
Don't combine `zoom` with `circle` or `arrow`.
