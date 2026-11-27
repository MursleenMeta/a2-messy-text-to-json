
import json
import subprocess
import sys
from pathlib import Path

from schema import Extracted


BASE_DIR = Path(__file__).resolve().parent

INPUT_PATH = BASE_DIR / "samples" / "inputs.json"

OUTPUT_PATH = BASE_DIR / "samples" / "outputs.json"


samples = json.loads(
    INPUT_PATH.read_text(encoding="utf-8")
)

results = []
failed = 0


for sample in samples:

    print(f"Running sample {sample['id']}...")

    process = subprocess.run(
        [
            sys.executable,
            str(BASE_DIR / "extract.py"),
            sample["input"]
        ],
        capture_output=True,
        text=True,
        encoding="utf-8",
        cwd=BASE_DIR
    )

    if process.returncode != 0:

        failed += 1

        results.append({
            "id": sample["id"],
            "type": sample["type"],
            "input": sample["input"],
            "status": "failed",
            "error": process.stderr
        })

        print("Failed")

        continue

    try:

        output = Extracted.model_validate_json(
            process.stdout
        )

        results.append({
            "id": sample["id"],
            "type": sample["type"],
            "input": sample["input"],
            "status": "passed",
            "output": output.model_dump()
        })

        print("Passed")

    except Exception as error:

        failed += 1

        results.append({
            "id": sample["id"],
            "input": sample["input"],
            "status": "failed",
            "error": str(error)
        })


OUTPUT_PATH.write_text(
    json.dumps(
        results,
        indent=2,
        ensure_ascii=False
    ),
    encoding="utf-8"
)

print(f"Results saved to {OUTPUT_PATH}")
print(f"Passed: {len(samples) - failed}/{len(samples)}")

sys.exit(1 if failed else 0)
