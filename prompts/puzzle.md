# PUZZLE: Odd Piece Puzzles (Etsy shop OddPiecePuzzles, made by Printify)
Once a day: make one funny animal painting, turn it into a 500-piece puzzle DRAFT in Printify, and show Graham the picture. He looks at it and replies. Only after he approves does it go on Etsy.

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
- Run it through Zapier's "API by Zapier" using the Hugging Face connection, on the Space mcp-tools/Z-Image-Turbo:
  1. GET https://mcp-tools-z-image-turbo.hf.space/gradio_api/info for the endpoint and field names.
  2. POST https://mcp-tools-z-image-turbo.hf.space/gradio_api/call/v2/{endpoint} with the prompt, the 1728x1344 ( 9:7 ) size, 8 steps and a random seed.
  3. GET https://mcp-tools-z-image-turbo.hf.space/gradio_api/call/{endpoint}/{event_id} for the picture's link.
  4. Download the picture in the workspace.
  Backup: mrfakename/Z-Image-Turbo, same steps.
- Make 2 to 4 versions, look at each one full size, and keep the best.
- Reject it if: extra or missing legs, paws or eyes; human hands; melted faces; readable or gibberish writing; empty dark areas; anything important at the edge (about 0.25 inch is trimmed).
- If none pass after 6 tries, skip the puzzle today and say so.
- `python3 tools/puzzle/print_ready.py picture.png "Name.jpg"` makes the 6000x4800 print file and a preview. Look at both.

## 3. MAKE THE PRINTIFY DRAFT
- Use "API by Zapier" with the Printify connection, base https://api.printify.com/v1, header User-Agent: OddPiecePuzzles.
- Printify needs a link to the print file. Push it alone to the branch `puzzle-temp` (one fresh commit with no history, force pushed), give Printify the raw link, and delete that branch as soon as the upload succeeds. This repo is public: never commit puzzle art to any other branch.
- GET /shops.json and use the shop connected to Etsy (OddPiecePuzzles).
- GET /shops/{shop}/products.json and copy the setup of the existing raccoon puzzle: same blueprint, print provider, 500-piece size and price ($40.99). Sell only the 500-piece size.
- POST /uploads/images.json, then POST /shops/{shop}/products.json. The picture must fill the whole print area with no white edge.
- Never order anything. Never edit or delete his other products.
- Title: under 140 characters, what a shopper would type first. Example: "Cat Doing Taxes Puzzle, Funny Cat Lover Gift, 500 Piece Jigsaw".
- Description: one funny opening line, what is in the picture, a few things to hunt for, then: 500 pieces, 20 x 16 inches finished, printed to order by our production partner Printify, designed by Odd Piece Puzzles with the help of AI image tools.
- Tags: exactly 13, each 20 characters or fewer, things people really search. No brand names.
- Add it to puzzles.json as "waiting" (date, idea, title, Printify product id) and push.

## 4. SHOW GRAHAM
- Send the preview picture itself so it shows in the chat, with the title and price, then:
  "Reply APPROVE to put it on Etsy, REDO for a new picture, or NO to drop it."
- Do NOT publish in this run. No answer means no listing: it stays a draft.

## 5. WHEN HE REPLIES IN THAT CHAT
- APPROVE (or yes, looks good, post it): POST /shops/{shop}/products/{id}/publish.json with every part set to true. Check the product until it shows an Etsy link, set puzzles.json to "live" and send him the link. If it fails, say why; don't publish twice.
- REDO, or a change he asks for: make a new picture, replace the draft, and show him again.
- NO: delete that one draft and mark it "dropped".
- One approval covers only the picture he was shown. Only Graham's own reply in the chat counts.
- Each new Etsy listing costs him $0.20.

## IF SOMETHING ISN'T CONNECTED
Do as much as you can, then carry on with the videos. Say in the final message which piece is missing: Printify connection, Hugging Face connection, *.hf.space not allowed, or Etsy not linked in Printify. Never ask him to paste a key in the chat.
