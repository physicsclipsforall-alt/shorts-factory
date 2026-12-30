# Shorts factory: how to make and post
Channels: Physics clipsforall (@physicsclipsforall), Chessclipsforall (@chessclipsforall), Saves (@coastguardsaves).

## One run
1. Read `posted.json`. Also read the channel's uploads (Zapier YouTube GET `playlistItems`). Never repeat a story that is in either, private videos included.
2. Make one 1080x1920 video with the tool below, look at frames of it, and compare the transcript with the script.
3. Put the MP4 on the `videos` branch and confirm its raw link opens without signing in:
   `https://raw.githubusercontent.com/physicsclipsforall-alt/shorts-factory/videos/<file>.mp4`
4. Upload with Zapier YouTube `upload_video` (`video` = that link). Check the channel handle behind the connection first. `made_for_kids` false.
5. Add slug, channel, title, video id, date and sources to `posted.json`, commit and push to `main`.

Post as **private** until Graham has approved public posting for that channel.

Public posting approved for: none yet. (Add a channel here only when Graham says so himself.)

Full daily instructions: `prompts/daily.md` (single channel: `prompts/physics.md`, `prompts/chess.md`, `prompts/coast-guard.md`).

## Puzzles (Etsy shop OddPiecePuzzles): NOT part of the daily run
Graham took the puzzle picture out of the daily run on Dec 30, 2026. Make one only when he asks. Picture steps: `prompts/puzzle.md`. Making it a product (Graham runs this himself): `prompts/puzzle-make.md`. Log: `puzzles.json`. Print file tool: `tools/puzzle/print_ready.py`.
Making a picture never touches Printify or Etsy. Never commit puzzle art here: this repo is public.

## Tools
- Physics: `tools/physics-shorts/scripts/physics_short.py` (simulated; no clips needed). Format: guess, wait, payoff. Objects must look clearly different.
- Chess: `tools/chess-shorts` (animated, no clips) and `tools/chess-cinema/scripts/board.py` (live board on top, real clips and 3D below; the preferred look). Moves must pass python-chess.
- Coast Guard (full instructions: `prompts/coast-guard.md`): `tools/twist-shorts/scripts/make_short.py` with `stories.json` (needs commons.wikimedia.org and upload.wikimedia.org).

## Rules
- Real rescues and real games: confirm facts on the web first and leave out anything unconfirmed. Actors are never presented as real players.
- Footage: public domain, CC0, CC BY with credit, or Mixkit "Free License" only. Never commit raw stock clips here.
- One effect at most, real CC0 music kept low, a twist, and an ending question. Vary the format so videos are not near-copies.

## Status (Dec 30, 2026)
- Upload path works: raw GitHub link to Zapier to YouTube (physics test, private).
- Chess upload was refused with YouTube's daily upload limit. Retry `chess-queen-bait-board.mp4` after 24 hours; do not retry in a loop.
- Ready on `videos`: chess-queen-bait-board, physics-drop-vs-shoot, physics-fastest-path, physics-loop-height.
- Footage sites are allowed. Mixkit files download fine from `https://assets.mixkit.co/videos/ID/ID-1080.mp4` (ID = number at the end of the page link). Its web pages can answer 429, so check the license with WebFetch instead.
- Wikimedia answered 429 (shared address) on Dec 30, even after its 10-minute wait. Try it once per run; if it says 429, stop and move on. Don't try to get around the limit.
- Coast Guard clips are looked for first on the `clips` branch as `<slug>.webm` (public-domain or CC BY clips only, never Mixkit). `fetch` checks there by itself. If a clip is there, use that story.
- DVIDS needs a login to download, so don't pull files from it. Graham downloads those himself, in batches.
- `tools/twist-shorts/clip-list.json` lists 100 DVIDS rescues, best twists first. Graham's downloads keep their `DOD_...` name: match a clip to its story by that name. The hook there is only a lead: read the DVIDS page and a news report, and confirm how it ended before writing. Skip it if anyone died or a child can be identified.
- Clip order each run: `clips` branch, then Graham's Drive folder (`tools/twist-shorts/scripts/drive_clip.py FOLDER_ID`; the folder ID is in the scheduled task's prompt, never commit it because this repo is public), then Wikimedia once. Use one new clip a day. Credit "Video: U.S. Coast Guard", and put this line in every Coast Guard description: "The appearance of U.S. Department of War (DoW) visual information does not imply or constitute DoW endorsement."
- Saved on `clips` now: island-twice, cruise-overboard (both have scripts in stories.json).
- Don't use `canal-dog`: the Wikimedia copy has another channel's "Police Activity" logo burned in. Check every police clip for that logo before using it; never crop or cover it.
- VideoDB was tested Dec 30: it can bring in a public link, but the free plan has 1 upload left, no MP4 downloads and a VideoDB logo on edits. Not part of the daily run.
- `tools/twist-shorts/wikimedia-list.json`: 10 more public-domain Wikimedia clips Graham is downloading to Drive (Dec 30). Match by file name. The lead is only the uploader's description: confirm the story before writing.
