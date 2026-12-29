# Motion

One loop is 4 seconds: 48 drawings, 12 a second. Last must meet first; the built-in stories do.

## Built-in stories
| `story` | What happens | Suits |
|---|---|---|
| `glance` | Holds a smile, eyes go one way, the other, one brow lifts, back to you | Someone grinning. The safest choice |
| `hello` | Brows pop up, two small nods, smile grows, settles | Warm, open faces; closed smiles |
| `thought` | Looks up at an idea, comes back to you a little warmer | Quiet or neutral faces |
| `smirk` | Slow look aside, back, one brow and one corner of the mouth go up | Dry, confident faces |
| `calm` | Blinks and a soft glance, almost nothing else | Serious photos, formal use |

Match the story to the person's expression in the photo. In a group, use different ones so the grid doesn't move in step. For several grinners: `glance`, then `hello`, `smirk`, `calm`.

## Custom
Replace the name with keyframes. Times run 0 to 1. Each step is `[time, value, ease]`: `s` smooth, `o` quick then settling, `i` slow start, `l` hold or linear.

```json
"story": {
  "look_x": [[0,0],[0.1,0,"l"],[0.18,0.8,"s"],[0.4,0.8,"l"],[0.5,0,"s"],[1,0,"l"]],
  "brow_r": [[0,0],[0.5,0,"l"],[0.6,1,"s"],[0.8,1,"l"],[0.96,0,"s"],[1,0,"l"]],
  "blink": [0.45, 0.88]
}
```
Tracks: `look_x` -1 left to 1 right, `look_y` 1 up, `brow_l` `brow_r` 0 to 1, `smile` added to the resting smile, `skew` lifts one corner, `nod`, `blink` a list of times.

- Start and end every track on the same value.
- Move, then **hold** for at least 0.15. Without holds it looks nervous.
- Eyes lead; brows and mouth follow a moment later.
- Hide a big eye move under a blink.
- Let a smile settle over 0.2 or more. A quick drop back to neutral is the thing people find creepy.
- With `teeth: false` the same stories work with closed lips.
- Keep `smile` changes under .4. For a grinner change the eyes, not the mouth.
