# "In this world…" Roblox Short: story pitch

## Step 1: Three ideas

1. **In this world, you grow every time someone says your name.**
   Pip is the size of a soda can because nobody ever says his name. Max is a
   giant because everyone does. Pip finally gets the whole school to chant his
   name. Then the clip goes viral and he can't stop growing.
   *Twist:* the last line dares viewers **not** to comment his name, so every
   comment "makes him taller."

2. **In this world, a timer above your head counts down to the moment you meet your soulmate.**
   A girl's timer hits 00:03 while she's alone in an empty classroom with her
   bully. *Twist:* the timer hits zero and the door opens, cut to black: "Who
   walked in?"

3. **In this world, your hair turns gray every time someone lies to you.**
   A girl's pink hair goes grayer through the day as she meets friends, her
   teacher and her mom. *Twist:* in the mirror, the last gray streak appears
   while she says "I'm fine." She was lying to herself.

### The pick: #1, "you grow every time someone says your name"

- **The rule is purely visual.** Tiny kid vs. giant reads instantly, even with
  the sound off. Image models handle size contrast far more reliably than
  on-screen numbers or timers, so the frames stay clean.
- **It hits a real feeling.** Feeling invisible and wanting to be noticed
  carries the emotion. Mom's "Goodnight, Pip" gives it a heart.
- **Giant-vs-tiny is a proven hook** on Roblox Shorts (see "Why Is This Giant
  Calling Me Boss?" in the reference).
- **The twist turns the comment section into part of the story.** "DON'T
  comment my name" is a dare, and every "Pip" in the comments plays along with
  the joke. A good pinned comment: *"every comment = +1 meter 📏"*.

## Characters (keep these fixed in every prompt)

| Character | Look |
|---|---|
| **Pip** (hero) | Tiny blocky boy, as tall as a soda can. Light tan plastic skin, messy chestnut-brown blocky hair with a cowlick, big round brown eyes, **oversized mustard-yellow hoodie with a white star patch**, navy shorts, red sneakers. |
| **Max** (giant) | Four times taller than everyone. Spiky platinum-blond hair, black sunglasses, red varsity jacket with white sleeves. |
| **Mom** | Normal size, warm smile, dark brown hair in a bun, sage-green cardigan. |

## Packaging

- **Title:** In this world, saying someone's name makes them taller… 😳 #roblox #shorts
- **Thumbnail / first frame:** scene 1 (tiny Pip next to a giant sneaker), or
  scene 22 (Pip's head above the clouds).
- **Pinned comment:** every comment = +1 meter 📏 … sorry Pip
- **Voice:** a fast, slightly deadpan TTS voice, like the usual Roblox story
  shorts, plus a soft sad piano that turns into a hype beat at scene 17.

The full shot list with timings, camera, expressions and OpenArt prompts is in
[`shot-list.md`](shot-list.md).

## Finishing the video

1. Generate each scene in OpenArt at 9:16 with the prompt from `shot-list.md`.
   Do scene 4 (Pip's hero shot) first, then add it as the reference image for
   the rest.
2. Save each image as `frames/scene-XX.png` (for example `frames/scene-04.png`).
3. Run `python3 tools/build.py video` to rebuild `out/animatic.mp4` with slow
   zooms and the captions burned in. Scenes without an image keep their
   placeholder card.
4. Add a voiceover and music in CapCut or a similar editor. If you'd rather
   style the captions there, `captions.srt` has the same 1–2 word timings.
