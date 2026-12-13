"""Print still and image-to-video prompts locally. Never submit a job."""
import json
import sys
from pathlib import Path


def prompts(path):
    shot = json.loads(Path(path).read_text())
    for stage in ("image", "motion"):
        fields = shot[stage]
        if not fields or not all(isinstance(v, str) and v.strip() for v in fields.values()):
            raise ValueError(f"Expected nonempty descriptions for {stage}")
        yield " ".join(v.strip() for v in fields.values())


if __name__ == "__main__":
    image, motion = prompts(sys.argv[1])
    print(f"STILL\n{image}\n\nMOTION PROPOSAL ONLY\n{motion}")
