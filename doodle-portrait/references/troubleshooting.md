# Troubleshooting

**Setup failed.** `run.sh` needs Python 3.9 to 3.12 (or `uv`) and the internet once, for about 250 MB of packages. If the machine already has the packages, run `python scripts/doodle.py ...` directly. On Linux, `libGLESv2` or `libEGL` missing: install `libgles2 libegl1`.

**The face finder (mediapipe) can't be installed.** Only `measure` needs it. With `opencv-python`, `numpy` and `pillow` alone:
`python scripts/doodle.py start photo.jpg -o work/asha --name Asha --eyes 412,530 566,528 --chin 490,745`
Give photo pixels for both pupils and the bottom of the chin, at full photo size. You get the straightened photo with the grid and an average bald face. Read the numbers off `measured.png` and set `face`, `brows`, `nose`, `mouth`, `hair` and `colors`. It takes more rounds; use `look` after each.

**No face found.** The face is too small, turned to a full profile, or covered. Crop closer and retry; otherwise ask for another photo.

**Group photo.** `faces.png` shows each face with its number (up to 8 per part of the picture). `--face 2` picks one.

**Turned head.** Over about 12 degrees the script slides the hair back over the face; over 25 it warns. Start the hair from a template (likeness.md), or ask for a front photo.

**Hat, hijab, turban.** The tracing may call it hair or miss it. Clear the hair it got wrong and add the headwear from portrait-file.md.

**Top of the hair cut off.** Finish the outline yourself; keep the curve the visible sides suggest.

**Shape of the picture.** One person is square (1440 px), two are wide 16:9 (`--square` to keep it square), three or more a square grid (2160 px).

**Blender.** Not needed. `--engine blender` renders with Grease Pencil, `--blend` also saves an editable file. Both need Blender 5 or newer; set `BLENDER=/path/to/blender` if it isn't found. The two look nearly the same. Without `--engine`, the built-in renderer is used.

**No ffmpeg.** `run.sh` brings its own. Without it you get a plainer mp4 and a GIF.
