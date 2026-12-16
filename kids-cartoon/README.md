# The Little Cat, Friendly Tiger & Clever Rabbit

A 2-minute children's cartoon in a soft 2D storybook style. It is 3840×2160 (4K), 16:9, 30 fps, with stereo sound.

- `little_cat_friendly_tiger_clever_rabbit_4k.mp4` is the finished video.
- `make_cartoon.py` draws every frame, makes the sound and encodes the video. It needs Python 3 with `pycairo` and `numpy`, plus `ffmpeg`.
- `assets/Fredoka.ttf` is the rounded font used for the title and speech bubbles. It is under the SIL Open Font License, included as `assets/Fredoka-OFL.txt`. Install it as a system font before rendering.

## Story

| Time | Scene |
|---|---|
| 0:00–0:20 | Morning forest. The little kitten, in a blue scarf, walks along looking for food. |
| 0:20–0:40 | By the river the kitten meets the white rabbit with the red backpack, who shares a carrot. They explore together. |
| 0:40–0:60 | A bush rustles and the baby tiger peeks out. The kitten is startled, but Tiggy smiles and says he's friendly. |
| 1:00–1:20 | The three friends find the little wooden bridge broken. The rabbit has an idea. |
| 1:20–1:40 | The rabbit organizes, the kitten carries small sticks, and Tiggy drags a big branch to fix the bridge. |
| 1:40–2:00 | The bridge is fixed. They cross, the sun shines, and they celebrate: "True friendship makes everything possible!" |

**Sound:** gentle music-box music (a little sadder when the bridge is broken), birdsong, wind, a river that gets louder near the water, kitten meows, a soft tiger-cub "mrrow", rabbit squeaks, and happy sparkle sounds. Everything is synthesized in the script.

## Re-rendering

```bash
python3 make_cartoon.py out.mp4              # full 4K render
python3 make_cartoon.py out.mp4 --scale 1    # faster 1080p render
python3 make_cartoon.py still --scale 1 --stills 25 48 103   # PNG stills at those seconds
```
