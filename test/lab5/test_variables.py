# // --- start AI code ---
import subprocess
import sys
from pathlib import Path

lab_folder = Path(__file__).resolve().parent
main = lab_folder.parents[1] / "src" / "main.py"

for source in sorted(lab_folder.glob("*.olympus")):
    print(f"=== {source.name}")
    result = subprocess.run(
        [sys.executable, str(main), str(source)],
        capture_output=True,
        text=True,
    )
    print(result.stdout, end="")
    print(result.stderr, end="")
    print(f"(exit {result.returncode})")
    print()

# // --- end AI code ---
