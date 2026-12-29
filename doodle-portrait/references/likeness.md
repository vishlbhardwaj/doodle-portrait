# Getting the likeness

## How to look
Squint at `look.png`, or shrink it to 200 px. If you could swap the name for someone else's and nobody would notice, it isn't done. Don't fix it by adding detail; find the biggest shape that is wrong.

Compare in this order: outline of hair plus face; where the hairline sits; distance from eyes to brows; jaw width against cheek width; then colours. Change one or two things a round and look again, or you won't know what helped.

A little more of what is already distinctive helps: if the brows are heavy, make them 10 to 15% heavier; if the forehead is tall, keep it all. Pulling features back to average is what makes portraits generic.

## Redrawing hair
The crayon edge adds about 2 units, so trace slightly inside the real outline.

For a turned head, cropped photo or messy tracing, first try the nearest template (`run.sh hair`), then bend its outline towards the photo. It is quicker than starting from nothing.

Keep the tracing when it is clean. Redraw when it has lumps, holes, a cut-off top, a turned head behind it, or when loose strands make a fussy edge.

1. Read 10 to 16 points of the real outline off `measured.png`, clockwise from the bottom left.
2. Write one closed `front` path with C curves: outer edge up and over, then back along the hairline. Corners at the parting and temples, soft everywhere else.
3. Write `back` as the same outer edge, closed low behind the ears or shoulders.
4. Strokes: start at the parting or crown and follow the fall. Dark near the parting, ears and underneath; light where it catches the light on top. Vary the lengths; leave a third of the hair empty.

By type:
- **Straight or wavy:** long strokes, 25 to 40 units, nearly parallel, bending together.
- **Curly:** soft bumps on the outline, 8 to 12 units each, and loose comma strokes inside. Not circles, not outlines of every curl.
- **Coily or afro:** a smooth, full outline with a slightly rough edge and small curved marks about 7 units long at `width` 1.1. Long strokes make it look straight.
- **Braids or locs:** separate long tapered shapes in `front`, each with two or three short cross marks.
- **Bun or ponytail:** an extra shape on layer `behind`, sitting above or beside the head.
- **Buzz cut:** `front` as a thin cap close to the skull, colour mixed halfway to the skin, no strokes.
- **Thinning:** draw the real hairline; a few strokes over skin. Don't invent hair.

## When the photo misleads
- **Wide smile:** cheeks widen and eyes narrow. The script allows for some of it. If the face looks heavy, bring the jaw in 2 to 3 units a side.
- **Phone selfie from close up:** the nose looks larger and the ears smaller than they are. Trust the default nose width.
- **Dark or coloured light:** pick `skin` from the evenly lit cheek, leaving out shiny highlights, and clothes from where the light falls. Check against a second photo.
- **Turned head:** the hair outline shows the back of the head, so don't trace it. Take from the photo only hairline height, volume on top, length and texture, and put those on a template.
- **Light hair or clothes on white:** give them enough tone to read on the white page.

## Common feedback and what it means
| They say | Usually |
|---|---|
| "Looks random" / "not me" | The hair outline or glasses are off. Go back to the photo, not to the file |
| "Looks old" | Lines on the face, brows too low, eyes too small, jaw too heavy, grey in the hair colour |
| "Looks like a child" | Eyes too big or too low, chin too short, forehead too tall for the jaw |
| "Looks fat" | Jaw path too round low down, neck too wide |
| "Looks angry" | Inner ends of the brows too low, or `rest` at 0 |
| "Too busy" | Halve the hair strokes, drop an extra |
