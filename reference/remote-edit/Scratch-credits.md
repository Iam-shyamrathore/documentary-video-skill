# Private cut / blue revision

Run `sh episodes/remote-fast/draft/build.sh` in a clean studio kit with
Node 22+, Chrome, uv, FFmpeg and shasum. Downloads JS dependencies and
Google Fonts. The saved sentence takes are the source of the offline
clock; do not regenerate them to rebuild. The optional voice.mjs records
the generation settings; the weights and cache are not bundled.

For the native HD proof, run `node render.mjs hd` then `uv run python check.py --hd`
from this directory after building the 720p reference. Both the Three.js
target and the 2D canvas render at 1920x1080. Run `node render.mjs thumbs`
and `uv run python compare.py` for three full-size JPEGs and the title sheet.
The receipts are conceptual illustrations, not evidence of a real transaction.

Original 3D remote, fictional app shortcuts, screens and illustrations:
remote.js and film.js. No screenshots or device benchmarks. The payment
paths are explanatory, not a representation of a specific contract.
Original score and detent sounds: clock.py. Temporary narrator: Kokoro-82M
v1.0 am_puck, speed 1.09 at synthesis, kokoro-js 1.2.1, Apache 2.0.
https://huggingface.co/onnx-community/Kokoro-82M-v1.0-ONNX
No stretching, compression or individual gain changes after recording.
One shared conversion gain protects the float samples from clipping when
exporting 16-bit PCM. The original float WAV files are unchanged.
Three.js (MIT); Barlow Condensed and DM Sans (SIL OFL 1.1; art/fonts.css).

See Facts.md for links and locators. Historical fee: The Verge (2020)
citing Bloomberg (December 2019, subscriber-only). The price is a secondary
account, not a rate card. Also corroborated by coverage of the same reporting:
https://www.nexttv.com/news/all-the-ways-roku-makes-money-on-its-platform
The million-customer example is arithmetic, not observed payment data.
Roku FY2025 Form 10-K p. 3 for the mechanism, The Verge November 2021 for
Vizio quarterly gross profit, Walmart February 2024 for the acquisition
announcement. None of those sources' photographs or layouts are reproduced.
Human review and release permission remain outstanding.
