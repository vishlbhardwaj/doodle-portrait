# Doodle portrait

A Claude skill that turns a photo of someone into a looping, hand-drawn crayon portrait that looks like them.

![Two crayon portraits, blinking and smiling](examples/mae-and-raja.gif)

You give Claude a photo. A script measures the face, traces the hair and picks the colours. Claude then compares the drawing with the photo, adds what the script can't see (glasses, beard, clothes), corrects it, and renders the video.

You get an mp4 and a still, plus a GIF or an editable Blender file if you ask. Several photos can go into one group video.

## Install

**Claude Code**

```bash
git clone https://github.com/vishlbhardwaj/doodle-portrait.git
mkdir -p ~/.claude/skills
cp -R doodle-portrait/doodle-portrait ~/.claude/skills/
```

**Claude app:** download `doodle-portrait.skill` from [Releases](https://github.com/vishlbhardwaj/doodle-portrait/releases) and upload it where you manage skills. This route is untested. The skill needs to run code and download packages, which some accounts block.

## Use

Share a photo and say something like:

> Turn me into an animated doodle. My name is Asha.

> Make doodle avatars of these four people, one each and one all together.

Best results come from a sharp, front-facing photo with all the hair in frame.

## Use it without Claude

```bash
cd doodle-portrait/doodle-portrait
scripts/run.sh measure photo.jpg -o work/asha --name "Asha"   # first draft, and look.png to compare
scripts/run.sh look work/asha/portrait.json                   # after editing portrait.json
scripts/run.sh render work/asha/portrait.json -o Asha.mp4 --gif
```

The draft gets the proportions; the likeness comes from editing `portrait.json`. Every field is explained in [portrait-file.md](doodle-portrait/references/portrait-file.md).

## Requirements

- Tested on macOS. Linux is untested. Windows would need WSL.
- `uv`, or Python 3.9 to 3.12. The first run downloads about 250 MB into `~/.cache/doodle-portrait`.
- Blender 5 or newer, only for the editable file.

## Limits

- Turned heads and cropped hair involve some guessing.
- Names are drawn in Latin letters only.
- Expect a few rounds of correction. Claude does most of them itself.

## Privacy

The scripts work on your computer and don't upload the photo. If you use it through Claude, Claude sees the photo you share. Please draw people who would be happy about it.

## Credits

Code: [MIT](LICENSE). The two bundled face models are Google's, from MediaPipe, under [Apache 2.0](doodle-portrait/assets/models/NOTICE.md). Example portraits and test photos are based on public-domain NASA portraits of Mae Jemison, Raja Chari and Jessica Watkins. NASA and the people shown do not endorse this project.
