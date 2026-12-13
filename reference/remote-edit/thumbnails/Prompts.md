# Who Bought the Buttons on Your TV Remote?

Each block is a separate 16:9 still-image prompt. For a more photographic
pass, use the corresponding JPEG as layout reference. Do not provide the
research board to the generator. Keep the title fixed across all three.

## A / Recognition: THIS IS AN AD

```text
Create a 16:9 editorial photograph for a consumer-business YouTube documentary. Imagine you have just noticed something strange about your own TV remote. Macro photograph, top-down, a single charcoal-black television remote resting on a matte deep cobalt blue tabletop. The remote fills the right 60 percent, tilted 14 degrees clockwise, top edge cropped off. The hero is the physical white rubber NETFLIX button with a crisp red wordmark near the middle of the photograph. Beside it is a quieter Prime Video key. A pair of white streaming shortcuts below, dark playback controls above. Real tactile molded plastic, tiny specks of dust, slight finger wear, sharp side light from a window, deep contact shadows. No glowing edges. Keep the left 40 percent clean navy. In that space typeset exactly THIS IS in white above AN AD in saturated yellow, enormous upright heavy condensed sans serif, thin dark outline. A single thick red curved arrow from under the headline points precisely to the lower left corner of the Netflix key. Do not obscure the name. No other headline, no hand, faces, money, TV screen, border or watermark. It must read as one instant discovery even at 160 pixels wide.
```

## B / Transaction: SOLD

```text
Make a striking 16:9 photographic still life, one black streaming TV remote and a real yellow retail hang tag on a deep blue seamless surface. Fill the right half with a close crop of the remote at a slight clockwise angle, enough to read the large red Netflix wordmark on one white physical shortcut key. Ordinary dark transport buttons above, neighboring shortcuts understated. Thread a fine white cotton string underneath that one key and attach it through a metal eyelet on an oversized canary yellow price tag on the left. The taut string must clearly attach to the single key, never to the end of the remote. The tag casts a soft shadow, has a subtle crease and exactly one black ink word, SOLD, in huge bold condensed capitals. One small printed barcode, no digits, no price. Make the key and the tag the only visual subjects. Hard directional light, tactile fibers and believable rubber, rich navy shadows. No arrows, no other overlay text, no floating coins, hands, people, cables or room decor.
```

## C / Ownership: YOUR REMOTE / THEIR BUTTON

```text
Design a 16:9 consumer technology documentary thumbnail. Straight-down tightly framed studio photograph of the lower half of a single black streaming TV remote, centered vertically, its top running out of the upper frame. Large playback controls above two rows of four physical shortcut keys in total. Place Netflix and Prime Video side by side on the top row of shortcuts. Sharp details, a slight sheen on well-used controls, hard side light and dark blue tabletop, no gradients to white. Dramatic editorial typography: on the left put exactly YOUR over REMOTE in white, on the right exactly THEIR over BUTTON in yellow. Condensed heavy upright type, big enough to read on a phone, never across the controls. Draw one short curved red arrow pointing from the right text to the edge of one branded key. No other text outside the remote, no price tags, logos floating in space, split screens, extra remotes or people. Keep bottom right corner clear for a duration badge.
```

## Finishing check

For unreliable lettering, generate the photo without the headline and arrow,
then add the text in Barlow Condensed ExtraBold in an editor. Reject distorted
brand names, unclear arrow targets and invented prices. The examples are
conceptual editorial illustrations, not photos of a verified device or evidence
of any particular deal. Verify logo use and brand-specific implications before
publication. A generic fallback is a single gold PLAY key amid white shortcuts.

`uv run python reference/remote-edit/thumbnails/design.py` from the studio
root redraws the three local illustrations and the feed-size review sheet.
