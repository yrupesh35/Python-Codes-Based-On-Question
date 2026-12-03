import subprocess
import sys
from pathlib import Path


project_dir = Path(__file__).resolve().parent.parent
input_file = project_dir / "input.txt"
output_file = project_dir / "output.txt"

if len(sys.argv) != 2:
    raise SystemExit("Select a Python file in the editor before running this task.")

script = Path(sys.argv[1]).resolve()
if not script.is_file() or script.suffix.lower() != ".py":
    raise SystemExit(f"Not a Python file: {script}")

result = subprocess.run(
    [sys.executable, str(script)],
    cwd=project_dir,
    input=input_file.read_text(encoding="utf-8"),
    capture_output=True,
    text=True,
    encoding="utf-8",
    check=False,
)

output_file.write_text(result.stdout + result.stderr, encoding="utf-8")
if result.returncode:
    raise SystemExit(result.returncode)
