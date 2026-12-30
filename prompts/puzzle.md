# PUZZLE PICTURE: Odd Piece Puzzles (Etsy shop OddPiecePuzzles)
Every day: make one new funny animal painting and send it to Graham. That is the whole job. Do not touch Printify or Etsy: Graham runs prompts/puzzle-make.md himself when he likes a picture.

## 1. PICK THE IDEA
- One pet or animal scene: animals doing a boring, everyday human chore, completely seriously. Pets most days (dogs, cats, hamsters, parrots, rabbits, goldfish), other animals sometimes.
- Examples: a cat doing its taxes at midnight, dogs stuck in a work meeting, a hamster assembling furniture with parts left over, pugs in line at the DMV, a parrot working a call center, raccoons at the laundromat, rabbits arguing over a grocery list.
- It must be funny in one second at thumbnail size. Then hide 4 to 6 small jokes for people to find while they build it.
- Read puzzles.json first. Never repeat an animal-and-chore pair, and change the animal and the room from the last 7.
- Original ideas only. No brands, logos, famous characters, celebrities, team names, or copies of an artist's painting.

## 2. MAKE THE PICTURE
- Look: the "dogs at the bar" picture Graham approved of. Realistic classical oil painting, lifelike animals, soft fur, Rembrandt lighting, warm amber and brown tones, gentle brushstrokes. Serious mood, absurd situation. Never Blender, 3D or cartoon.
- Prompt pattern: "Realistic classical oil painting. [2 to 4 animals, each with its own expression and one piece of clothing] [doing the chore], facing the viewer. [Paws or claws described; no human hands.] [5 or 6 props.] Behind them [room, lamp, window, a gold framed portrait that is a joke]. Lifelike animal anatomy, finely painted soft fur, glossy expressive eyes. Rembrandt lighting, rich amber and brown tones, soft visible brushstrokes, museum quality, serious mood, absurd situation, richly detailed everywhere, bright enough to see the whole scene. No text, no letters, no numbers."
- Use only Z-Image-Turbo or Qwen-Image (both Apache 2.0, so selling is allowed). Not FLUX dev.
- Use the Hugging Face connector tool that generates an image with the Space mcp-tools/Z-Image-Turbo (search the available tools for "Z-Image"). Settings: resolution "1728x1344 ( 9:7 )", steps 8, random_seed true. If only dynamic_space is offered, try its invoke on that Space.
- Save the picture into the workspace from the tool result. It must be at least 1500 px wide.
- If the connector is missing or refuses, do not look for a way around it. Send Graham today's idea and full picture prompt instead, and say the "Puzzle Painter" connector needs attention.
- Make 2 to 4 versions, look at each one full size, and keep the best.
- Reject it if: extra or missing legs, paws or eyes; human hands; melted faces; readable or gibberish writing; empty dark areas; anything important at the edge (about 0.25 inch is trimmed).
- If none pass after 6 tries, skip the puzzle today and say so.
- `python3 tools/puzzle/print_ready.py picture.png "Name.jpg"` makes the 6000x4800 print file and a preview. Look at both.

## 3. SEND IT
- Send the preview so it shows in the chat, and the full print file. The repo is public, so never commit puzzle art to it.
- Add the idea to puzzles.json (date, idea, suggested title, status "picture sent") and push.
- Say: suggested title, the jokes hidden in it, and "Like it? Paste your puzzle prompt in this chat. Want another? Say REDO."
- On REDO in that chat, make a new one.
