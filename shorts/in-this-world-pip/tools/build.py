#!/usr/bin/env python3
"""Build the docs, captions and animatic for the "In this world…" Pip short.

    python3 tools/build.py docs    # shot-list.md + captions.srt from scenes.json
    python3 tools/build.py video   # out/animatic.mp4 (1080x1920, 30 fps, silent)

Frames are read from frames/scene-XX.(png|jpg|jpeg|webp). A scene with no
frame yet gets a placeholder card with its description, so the cut can be
timed before every image exists.
"""
import json
import math
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SCENES = json.loads((ROOT / "scenes.json").read_text())
W, H, FPS = 1080, 1920, 30
FONT_BOLD = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
FONT_REG = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"


def full_prompt(scene):
    chars = " ".join(SCENES["characters"][c] for c in scene["chars"])
    return f"{scene['prompt']} {chars} {SCENES['style']}"


def caption_chunks(scene):
    """Split a scene's duration evenly across its caption chunks."""
    caps = scene["captions"]
    step = (scene["end"] - scene["start"]) / len(caps)
    return [(scene["start"] + i * step, scene["start"] + (i + 1) * step, c) for i, c in enumerate(caps)]


def ts(t):
    ms = int(round(t * 1000))
    return f"{ms // 3600000:02}:{ms // 60000 % 60:02}:{ms // 1000 % 60:02},{ms % 1000:03}"


def docs():
    lines = [
        f"# Shot list: {SCENES['title']}",
        "",
        f"{len(SCENES['scenes'])} scenes · {SCENES['scenes'][-1]['end']:.0f} s · a cut every 2–3.5 s · 9:16.",
        "Captions go on screen one or two words at a time (see `captions.srt`).",
        "",
        "## Step 2: Scene by scene",
        "",
        "| # | Time | Narration | On screen | Shot | Expression |",
        "|---|---|---|---|---|---|",
    ]
    for s in SCENES["scenes"]:
        lines.append(
            f"| {s['id']} | {s['start']:.1f}–{s['end']:.1f}s | {s['narration']} | {s['screen']} "
            f"| {s['shot']} | {s['expression']} |"
        )
    lines += [
        "",
        "## Step 3: OpenArt prompts",
        "",
        "Each prompt is the scene description, then the fixed character sheet for whoever is in the "
        "shot, then the shared style block. Keeping those last two word-for-word identical is what holds "
        "the look steady. Generate at **9:16**. For every scene after the hero shot (scene 4), add the "
        "hero image as a **reference image** (image-to-image) so Pip's face, hair and hoodie stay the same.",
        "",
        "**Style block (every prompt):**",
        "",
        f"> {SCENES['style']}",
        "",
    ]
    for s in SCENES["scenes"]:
        lines += [f"### Scene {s['id']} · {s['shot']}", "", "```text", full_prompt(s), "```", ""]
    (ROOT / "shot-list.md").write_text("\n".join(lines))

    srt = []
    n = 1
    for s in SCENES["scenes"]:
        for a, b, c in caption_chunks(s):
            srt += [str(n), f"{ts(a)} --> {ts(b)}", c, ""]
            n += 1
    (ROOT / "captions.srt").write_text("\n".join(srt))
    print("wrote shot-list.md and captions.srt")


# ---------------------------------------------------------------- video
def video():
    from PIL import Image, ImageDraw, ImageFilter, ImageFont

    font_cap = ImageFont.truetype(FONT_BOLD, 120)
    font_small = ImageFont.truetype(FONT_REG, 44)
    font_tag = ImageFont.truetype(FONT_BOLD, 54)

    def cover(img, w, h):
        r = max(w / img.width, h / img.height)
        img = img.resize((math.ceil(img.width * r), math.ceil(img.height * r)), Image.LANCZOS)
        x, y = (img.width - w) // 2, (img.height - h) // 2
        return img.crop((x, y, x + w, y + h))

    def wrap(draw, text, font, width):
        words, out, cur = text.split(), [], ""
        for w_ in words:
            t = (cur + " " + w_).strip()
            if draw.textlength(t, font=font) <= width:
                cur = t
            else:
                out.append(cur)
                cur = w_
        return out + [cur]

    def placeholder(scene):
        img = Image.new("RGB", (W, H), (24, 26, 38))
        d = ImageDraw.Draw(img)
        d.text((W // 2, 300), f"SCENE {scene['id']}", font=font_tag, fill=(255, 210, 60), anchor="mm")
        d.text((W // 2, 380), scene["shot"].upper(), font=font_small, fill=(160, 170, 200), anchor="mm")
        y = 560
        for ln in wrap(d, scene["screen"], font_small, W - 160):
            d.text((W // 2, y), ln, font=font_small, fill=(230, 232, 240), anchor="mm")
            y += 62
        d.text((W // 2, H - 260), "(image not generated yet)", font=font_small, fill=(110, 115, 140), anchor="mm")
        return img

    def load(scene):
        for ext in ("png", "jpg", "jpeg", "webp"):
            p = ROOT / "frames" / f"scene-{scene['id']:02}.{ext}"
            if p.exists():
                # Render a little larger than the frame so the slow zoom never shows edges.
                return cover(Image.open(p).convert("RGB"), int(W * 1.12), int(H * 1.12)), True
        return placeholder(scene), False

    def caption(text, t_in):
        """One caption chunk with a short pop-in, as an RGBA layer."""
        layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        d = ImageDraw.Draw(layer)
        pop = 1.0 + 0.18 * max(0.0, 1 - t_in / 0.12)
        size = int(120 * pop)
        f = font_cap if size == 120 else ImageFont.truetype(FONT_BOLD, size)
        lines = wrap(d, text, f, W - 120)
        y = int(H * 0.60) - (len(lines) - 1) * size // 2
        for ln in lines:
            d.text((W // 2 + 8, y + 10), ln, font=f, fill=(0, 0, 0, 150), anchor="mm",
                   stroke_width=14, stroke_fill=(0, 0, 0, 150))
            d.text((W // 2, y), ln, font=f, fill=(255, 255, 255), anchor="mm",
                   stroke_width=14, stroke_fill=(0, 0, 0))
            y += int(size * 1.05)
        return layer

    out = ROOT / "out"
    out.mkdir(exist_ok=True)
    dst = out / "animatic.mp4"
    total = SCENES["scenes"][-1]["end"]
    ff = subprocess.Popen(
        ["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
         "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "medium", "-crf", "20",
         "-pix_fmt", "yuv420p", "-movflags", "+faststart", str(dst)],
        stdin=subprocess.PIPE,
    )
    have = 0
    cap_cache = {}
    for idx, s in enumerate(SCENES["scenes"]):
        base, real = load(s)
        have += real
        chunks = caption_chunks(s)
        n = round((s["end"] - s["start"]) * FPS)
        zoom_in = idx % 2 == 0
        for k in range(n):
            t = s["start"] + k / FPS
            p = k / max(1, n - 1)
            if real:
                z = 1.0 + 0.10 * (p if zoom_in else 1 - p)  # slow push-in / pull-out
                cw, ch = int(W * 1.12 / z), int(H * 1.12 / z)
                x = (base.width - cw) // 2
                y = (base.height - ch) // 2
                frame = base.crop((x, y, x + cw, y + ch)).resize((W, H), Image.BILINEAR)
            else:
                frame = base.copy()
            for a, b, c in chunks:
                if a <= t < b or (c == chunks[-1][2] and t >= a):
                    t_in = t - a
                    key = (c, round(min(t_in, 0.12), 3))
                    if key not in cap_cache:
                        cap_cache[key] = caption(c, t_in)
                    frame.paste(cap_cache[key], (0, 0), cap_cache[key])
                    break
            ff.stdin.write(frame.tobytes())
    ff.stdin.close()
    ff.wait()
    print(f"wrote {dst.relative_to(ROOT)}: {total:.1f}s, {have}/{len(SCENES['scenes'])} scenes have images")


if __name__ == "__main__":
    {"docs": docs, "video": video}[sys.argv[1] if len(sys.argv) > 1 else "docs"]()
