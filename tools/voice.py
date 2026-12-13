import argparse
import json
import os
from pathlib import Path
from urllib.parse import urlencode
from urllib.request import Request, urlopen

from gate import check_take, take_fingerprint


def speak(text, model):
    query = urlencode(dict(model=model, encoding="linear16", container="wav", sample_rate=48000))
    request = Request(
        f"https://api.deepgram.com/v2/speak?{query}",
        data=json.dumps({"text": text}).encode(),
        headers={"Authorization": "Token " + os.environ["DEEPGRAM_API_KEY"],
                 "Content-Type": "application/json"},
    )
    with urlopen(request, timeout=120) as response:
        return response.read()


def narrate(script, output, model="flux-jordan-en", generate=False, send=speak):
    text = script.read_text(encoding="utf-8").strip()
    if not text or len(text) > 1800:
        raise ValueError("Use one narration section of 1-1800 characters.")
    print(f"{model}: {len(text)} characters -> {output}")
    if not generate:
        print("Preview only. No request sent.")
        return
    if output.exists():
        raise FileExistsError(output)
    check_take(script, output, model)
    output.parent.mkdir(parents=True, exist_ok=True)
    # A timeout can still incur a charge. A second attempt needs reconciliation.
    receipt = output.with_suffix('.request')
    with receipt.open('x') as file:
        file.write(f'{model}: {len(text)} characters requested\n')
    audio = send(text, model)
    if len(audio) <= 44 or audio[:4] != b"RIFF" or audio[8:12] != b"WAVE":
        raise ValueError("Expected WAV audio. Check usage before retrying.")
    with output.open("xb") as file:
        file.write(audio)
    if script.read_text(encoding="utf-8").strip() != text:
        raise ValueError("Script changed during generation; reconcile before reuse.")
    with output.with_suffix('.verified').open('x') as file:
        file.write(take_fingerprint(script, output, model))


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("script", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("--model", default="flux-jordan-en")
    parser.add_argument("--generate", action="store_true")
    args = parser.parse_args()
    if args.generate and not os.getenv("DEEPGRAM_API_KEY"):
        parser.error("Set DEEPGRAM_API_KEY locally first.")
    narrate(**vars(args))
