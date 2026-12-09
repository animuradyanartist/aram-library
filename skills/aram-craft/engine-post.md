# The `post` object for Aram's engine (kit/make.py)

Canvas 1080x1350, origin top-left, pixels. Keep text 76 px from the sides, below y=120 and above y=1180.

```json
{"t": "photo", "photo": "<photo id from the list>", "pos": "50% 40%",
 "tone": {"top": 0, "bot": 0.55, "mid": 0.05},
 "ink": "#FFFFFF", "box": [76, 930, 860], "size": 64,
 "head": "ԵՐԿՈՒ ՏՈՂ|ՎԵՐՆԱԳԻՐ", "sub": "Մեկ կարճ տող", "sub_size": 32}
```
- `t`: "photo" (photo fills the post) or "flat" (brand colour field; optional `"inset": {"photo": id, "box": [x, y, w, h], "pos": "50% 50%", "marks": false}`).
- `pos`: CSS object-position, the crop.
- `tone`: darkening (photo posts) in the brand's tone colour: `top` and `bot` are 0..0.8 gradients from the top and bottom edge, `mid` 0..0.3 over everything. Put tone only on the side where the text is.
- `box`: [x, y, width] of the text block, left aligned; `size`: headline px, 56 to 84; `|` breaks the line. `ink`: text colour with strong contrast to what is behind it.
- Optional: `"label"` (tiny line above the headline), `"foot": ["left", "right"]` (small bottom line), `"brand": false` to hide the brand name.
- `"fit": true` (+ optional `"fit_min"`): the headline shrinks from `size` to the brand's minimum until it fits its box; if it cannot, the FIT check fails (shorten the words).

## Fonts (brand.json, not per post)
The brand's faces come from `fonts/registry.json`: `head_face`, `head_latin_face`, `head_latin_size`, `head_lh`, `head_track`, `head_weight`, `head_stretch`, `head_kern`, `head_features`, `sub_face`, `label_face` (`docs/typography.md` §4). Before rendering, every character is checked against the face that sets it (MISSING-GLYPH) and the Armenian marks and capitals (ARM-*); after rendering the browser proves which font drew each letter (FONT-SUBST). Write only marks the face has.

## Independent typographic blocks (optional)
Use `type_blocks` on photo or flat to replace the legacy stacked headline/label/sub. Keep the headline in `head` for metadata, and match it to the one head block. Example:
```json
{"t":"flat","head":"A meaningful headline","type_blocks":[{"role":"head","text":"A meaningful|headline","box":[76,260,900],"size":80,"ink":"#123456"},{"role":"sub","text":"One supporting line","box":[76,860,900],"size":40,"ink":"#123456"}]}
```
1–5 blocks, exactly one head. Roles: head/sub/label. A block may take `"fit": true` and `"fit_lines"` (responsive fitting inside its box). Each has text, integer [x,y,width], size, optional hex ink and left/center/right alignment. Existing automatic text overlap/edge/headline-size checks still apply. Use only where the composition requires distinct placement; do not turn every post into multiple cards. Old posts remain unchanged.
