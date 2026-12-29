# portrait.json

Everything drawn comes from this file. Units: a 200 x 200 box, x to the right, y **down**. Eyes sit on y=107, the chin on y=185, the middle of the face on x=102. `l` is the left side **of the picture**. `measured.png` shows the photo with this grid on it, so you can read positions straight off.

**Clothes are placed differently.** The head is drawn a little smaller and higher than the grid (chin at about y=168 on the page), but layer `body` is not. For anything on the clothes ignore `measured.png` and use these: shoulders start at y=172, collar points reach y=197, the bottom edge is y=208 and x runs 6 to 198. Marks below 206 fall off the figure; the name is at y=247. Check them in the finished-frame panel of `look.png`.

Contents: [Fields](#fields) · [Beard](#beard) · [Glasses](#glasses) · [Clothes](#clothes) · [Hair](#hair) · [Extras](#extras) · [Ready-made shapes](#ready-made-shapes)

## Fields

| Field | What it does |
|---|---|
| `name` | Handwritten below. `""` for none. Latin letters, digits, `- . ' &`; accents are dropped |
| `story`, `smile` | See motion.md. `smile` is the resting mouth: 0 closed, .1 closed smile, .4 some teeth, .85 grin. For a serious face set `smile` 0 **and** `mouth.rest` 0 |
| `teeth` | `false` keeps the lips together: smiles then lift the corners instead of opening |
| `lashes` | 0 to 1. Thicker upper line and a flick at the outer corner. Use when lashes or eye make-up show in the photo, not by gender. .3 is natural, .8 is made up |
| `colors` | `skin`, `line` (drawn lines on skin), `shade` (nose side, neck), `blush`, `lip`, `mouth`, `iris`, `brow`, `hair`, `hair_dark`, `hair_light`. To change `skin` use the `skin` command, so the others follow |
| `face` | SVG path (M L C Z only) of the head outline |
| `eyes.l/r` | `x y w h` centre and half sizes, `tilt` up at the outer corner, `hood` 0 to .35 for heavy lids |
| `brows.l/r` | `pts` five points from left to right, `thick` 1.7 fine, 2.4 usual, 3.1 heavy |
| `nose` | `x top base w`, `tip` .8 flat to 1.4 round. Keep `w` at 9 to 14: noses drawn at true width look too big |
| `mouth` | `x y`, `closed` and `grin` half widths, `upper` and `lower` lip thickness, `rest` corner lift when closed (1.2 plain, 3.4 closed smile, 0 serious), `open` depth of the grin |
| `ears` | `y h w`, `left` and `right` are the x of each ear's middle; lobes are at `y + h`, `show: [left, right]` |
| `neck` | half width, 18 slim to 28 heavy |

`photo`, `measured`, `warnings`, `eyes.*.open`, `ears.found`, `clothes.seen` and `hair.kind/texture/length` are notes from measuring; changing them does nothing.

## Beard
`{"kind": "none|stubble|short|full|moustache|goatee", "color": "#..", "cheek": 0.5, "top": 104, "drop": 5}`
`cheek` is the line across the cheek: 0 high and full, 1 trimmed low along the jaw. `top` is where it starts beside the ears; match it to the bottom of the hair, or about 126 for someone bald. `drop` is how far it hangs below the chin: 5 usual, 12 big and bushy. White or grey beard: use a tone, not white, such as `#D3CFC8`, or it disappears into the page and the collar.

## Glasses
`{"kind": "none|round|oval|rect|aviator|cat", "color": "#..", "weight": 1.2, "w": 17, "h": 12, "dy": 1.5, "browline": false, "lens": "#.."}`
`weight` .7 wire, 1.2 normal, 1.8 chunky; rimless is .5 in a pale grey. `glint` true or false draws a small white shine; thin frames have none unless you ask. `w`/`h` are half sizes and `dy` moves them down: read all three off `measured.png`. Real frames run from 16 to 22 wide. `lens` only for sunglasses. `browline` thickens the top edge; skip it if the frame sits on the brows, since the two merge into one bar.

## Clothes
`{"kind": "tee|crew|vneck|turtleneck|hoodie|shirt|suit|blazer|band|tank|custom", "color": "#.."}`
- `shirt`: `"open": 1` for an open collar, `"inner"` for a tee showing in the opening. Also the best start for a uniform or zip jacket.
- `tank`: sleeveless vest with bare shoulders, for basketball or athletics.
- Sports kit: `tee`, `crew`, `vneck` and `tank` take `"trim"` (collar colour) and `"stripes"` (colour of vertical bands, `"stripe_width"` 13).
- `suit`: `"inner"` shirt colour, `"tie"` or `"bow"` colour (leave out for an open collar). `blazer`: `"inner"` tee colour.
- `hoodie`: `"cord"` colour.
- `band`: closed standing collar with buttons, for a bandhgala, Nehru jacket, kurta or sherwani. `"button"` colour.
- `custom` draws only the neck; draw the garment as `extras` on layer `body`. Use for a sari, dress or space suit.
`seen` lists the colours found in the photo, biggest area first.

## Hair
`back` sits behind head and neck, `front` over the face. Both are lists of closed paths. `dark` and `light` are lists of open strokes, 10 to 14 each, that follow the fall of the hair. `width` is stroke thickness. Set all lists to `[]` for a shaved head. `width` 1.1 suits short curls, 1.55 most hair. How to redraw: likeness.md.

Ready-made: `run.sh hair work/asha/portrait.json coily-crop`. Also `short-curls`, `short-side-part`, `swept`, `slicked-back`, `long-straight`. It keeps this person's hair colours.

## Extras
Added marks: `{"layer": "...", "type": "shape|mark", "d": "M.. C..", "color": "#..", ...}`
- `layer`, back to front: `behind`, `body`, `skin` (on the face, under the eyes), `hair` (over the hair), `top` (over everything).
- `shape` is filled: `edge` crayon edge (1.6; use .6 to .9 for tiny things), `tooth` 0 to 1 paper showing through.
- `mark` is a stroke: `width`, `taper` .4 pointed to .95 even.
- `color` can be a name from `colors` (`"skin"`, `"shade"`, `"hair"`), so it follows when that changes.
- `d` can also be `{"ellipse": [x, y, rx, ry]}`.
- `move`: `head`, `hair` (sways a little) or `body`. The default fits the layer.

## Ready-made shapes
Change the numbers to fit this head: read them off `measured.png`.

```jsonc
// hairband
{"layer":"hair","move":"hair","color":"#1E1C22","d":"M50 106 C48 70 66 42 102 40 C138 42 158 70 157 106 L149 100 C146 72 130 58 102 57 C74 58 58 74 55 102 Z"}
// stud, then hoop (x = ears.left or ears.right, y = ears.y + ears.h)
{"layer":"skin","color":"#F3EFE6","edge":0.8,"tooth":0,"d":{"ellipse":[152,136,1.8,1.8]}}
{"layer":"top","type":"mark","move":"head","color":"#D9A441","width":0.8,"taper":0.95,"d":{"ellipse":[152,143,5,7]}}
// bindi; mole; nose stud
{"layer":"skin","color":"#B3202C","edge":0.6,"tooth":0,"d":{"ellipse":[102,92,2,2.4]}}
{"layer":"skin","color":"#6B3F2C","edge":0.4,"tooth":0,"d":{"ellipse":[122,146,1,1]}}
{"layer":"top","move":"head","color":"#E9D9A6","edge":0.5,"tooth":0,"d":{"ellipse":[112,136,1.1,1.1]}}
// cap: crown, then brim. Remove hair above the brim
{"layer":"hair","move":"head","color":"#2B4C7E","d":"M50 76 C48 40 70 22 102 22 C134 22 156 40 154 76 C130 68 74 68 50 76 Z"}
{"layer":"hair","move":"head","color":"#223D66","d":"M46 78 C70 66 134 66 158 78 C150 88 128 83 102 83 C76 83 54 88 46 78 Z"}
// hijab: cloth behind, then two halves that leave the face open. Set the hair lists to [] and ears.show to [false,false]
{"layer":"behind","color":"#6F8F86","d":"M102 24 C146 24 164 64 162 108 C162 146 170 170 172 196 L32 196 C34 170 42 146 42 108 C40 64 58 24 102 24 Z"}
{"layer":"hair","move":"head","color":"#7FA197","d":"M104 26 C58 26 41 66 43 110 C45 152 56 188 104 206 L104 187 C74 185 59 158 56 122 C53 84 68 56 104 55 Z"}
{"layer":"hair","move":"head","color":"#7FA197","d":"M100 26 C146 26 163 66 161 110 C159 152 148 188 100 206 L100 187 C130 185 145 158 148 122 C151 84 136 56 100 55 Z"}
{"layer":"hair","type":"mark","move":"head","color":"#5E7E75","width":1.6,"d":"M52 132 C58 166 80 190 118 198"}
// turban: two wraps over the hairline, then fold lines as marks
{"layer":"hair","move":"head","color":"#C8542E","d":"M46 90 C36 52 62 12 102 10 C142 12 168 52 158 90 C146 72 124 62 102 52 C80 62 58 72 46 90 Z"}
{"layer":"hair","type":"mark","move":"head","color":"#9E3D1E","width":1.6,"d":"M52 74 C70 52 92 40 104 24"}
```
