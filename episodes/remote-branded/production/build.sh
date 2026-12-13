#!/bin/sh
set -eu
cd "$(dirname "$0")"
test ! -e natural/review.mp4 || { echo 'Rebuild in a fresh copy; review.mp4 already exists.' >&2; exit 1; }
shasum -a 256 -c originals.sha256
uv run python ../../../tools/gate.py .. production
uv run python conform.py
node ../draft/render.mjs jordan
uv run python ledger.py
uv run python ../../../tools/gate.py .. review
