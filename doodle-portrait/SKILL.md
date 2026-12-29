---
name: doodle-portrait
description: Turn a photo of a person into an animated, hand-drawn wax-crayon doodle portrait that looks like them - a looping video (mp4, GIF, optional Blender Grease Pencil file) on white with their name handwritten below. Use whenever someone shares a selfie, headshot, team photo or portrait and wants a doodle, cartoon, avatar, crayon or grease-pencil version, an animated profile picture, or a grid of doodle avatars for a team, family or set of well-known people, even if they never say "animated". Measures the face from the photo first, so the likeness is right early. Works without Blender. Not for photo editing, realistic portraits, or drawings of objects and places.
---

# Doodle portrait

Photo in, looping crayon portrait out. A 4 second loop of a small, front-facing bust on a lot of white: it blinks, looks about, smiles, and is recognisably that person.

A script measures the photo and writes a first drawing. That draft gets the proportions right but it is not finished: it cannot see glasses, beards, collars, earrings, hairbands or attitude. **Your job is the second half: look, correct the file, look again.** People judge these in one glance, and the usual complaint is "that isn't me", so settle the likeness before showing motion.

## Steps

Commands use `scripts/run.sh` in this skill's folder. The first run sets up its own Python environment.

1. **Get the photo.** One clear face, looking at the camera, whole hair in frame. If several photos are given, use the sharpest front view to measure and the others to check hair, glasses and clothes. If only a poor photo exists, go on and say what it limits. Ask only for what you can't see: at most, the name to write below. For well-known people, look up *recent* photos first; hair, glasses and weight change, and drawing from memory comes out wrong.
2. **Measure.** `run.sh measure photo.jpg -o work/asha --name "Asha"`. Read every line under `warnings`. In a group photo it numbers the faces in `faces.png`: find the person who is meant and add `--face N`. If nobody there fits the description, stop and ask. A name under the wrong face is the worst mistake this skill can make.
3. **Look.** Open `work/asha/look.png`. Top: straightened photo, drawing at the same scale, finished frame. Bottom: half and half, the drawing's outline over the photo, original photo. Open the original at full size too.
4. **Correct `work/asha/portrait.json`.** Go through the likeness list below, then `run.sh look work/asha/portrait.json`. Repeat until nothing on the list is wrong; two or three rounds is normal. Fix everything you can see in one pass, not one thing per pass. Fields and copy-paste shapes: `references/portrait-file.md`. Hair that needs redrawing, or a likeness that is stuck: `references/likeness.md`.
5. **Pick the motion.** Set `story`, then `run.sh story work/asha/portrait.json` and read the 12 moments as if you had never seen them. Choices and custom timing: `references/motion.md`.
6. **Render.** `run.sh render work/asha/portrait.json -o out/Asha.mp4 --gif`. You get a 16 second mp4 (the loop four times; `--loops` changes it), a GIF of one loop, and a still. For several people pass all their files to one command for the grid, and render each alone too. Add `--blend` if they want to edit it in Blender (5 or newer). The command checks the loop, the edges and jumps; fix any `FAIL`.
7. **Hand over** the video and a still. Say in one line what you matched from the photo, and ask about the one thing you are least sure of.

## Likeness list

Look at the photo and answer each one. In order of how much it matters at first glance:

0. **Skin colour.** Compare with the evenly lit part of the cheek, not the shiny spots, and correct a dark or tinted photo. Never lighten someone; if in doubt go a touch deeper. Set it with `run.sh skin work/asha/portrait.json "#B97A52"`, which moves the related colours too.
1. **Hair silhouette.** Same outline, parting, hairline height, volume and length? One clear shape with a few drawn strokes beats many small bits. Remove stray lumps the tracing picked up from the background.
2. **Glasses.** The script never adds them. Match shape, thickness and size.
3. **Beard.** The script only adds a beard it is sure of. Look: clean, stubble, short, full, moustache, goatee? A shadow under the jaw is not a beard.
4. **Face shape.** Compare jaw and chin in the outline panel. Edit `face` if it is wider or rounder than the person. If the head was turned, the outline panel can't judge this; go by the photo.
5. **Brows and eyes.** Brow thickness, angle and colour carry most of the character. Check iris and brow colours by eye; sampled ones are weak on small photos and behind glasses.
6. **Mouth.** Rest it in the expression they really have. `teeth: false` keeps the lips shut in every story, so use it whenever the photo shows a closed mouth.
7. **Clothes.** The draft is a plain tee in the biggest colour it saw, which may be the shirt under a jacket, or too dark in a dark photo. Give them what they are wearing: collar, suit, hoodie, neckline. For an athlete or performer, their kit or signature look can say more than the suit in one photo.
8. **The one thing.** What would a friend mention first: a gap in the brow, big earrings, a hairband, freckles, a hijab, a turban? Add it through `extras`. One or two, not everything (a garment built from extras doesn't count).
9. **Clean edges.** No spikes at the crown, steps in the jaw or white gaps between hair and face.

`measured.distinctive` lists proportions that differ from typical ones. Use it as a hint and trust your eye: it can't see brows, hair or style, and a wide smile or odd angle skews it.

## Taste rules

These come from many rounds of real feedback. Break one only if the person asks.

- **Always front-facing. Never turn or tilt the head**, even if the photo does. Rotating a flat drawing looks wrong. Life comes from eyes, brows, mouth and a small nod.
- **No age marks.** No eye bags, smile lines, wrinkles or grey dabs; they add twenty years. Real grey or white hair is fine.
- **One readable story per loop**, understood without sound. If you have to explain an expression, it is the wrong one.
- **Hold one main expression.** Small eye and brow moves on a held smile beat switching between smile and neutral. The mouth always stretches from one state to the next, never swaps.
- **No props, bubbles, rockets or lightbulbs** beside the head. They were tried and removed every time.
- **Small in the frame**, about 40% of its height, with the name small and clearly below the figure.
- **Calm texture.** The crayon grain is pinned to the shapes. Don't add boil or flicker.
- **Kind, not mocking.** Exaggerate shape a little, never flaws. Draw a disability aid, scar or birthmark if the person would expect to see it; leave out a passing spot or tired eyes.

## People and photos

Draw people who are asking for themselves, or who the user can reasonably speak for (their team, family, friends), and well-known people in a friendly way. Don't draw anyone sexualised or to humiliate them. Everything runs on the machine the skill is on; don't upload the photo to another service. Only measure and draw from the picture; don't guess who a stranger is.

## If something doesn't work

`references/troubleshooting.md` covers setup failing, no internet, no face found, turned heads, cropped hair and hats. When the face finder can't be installed, `run.sh start` lets you place the photo by hand.
