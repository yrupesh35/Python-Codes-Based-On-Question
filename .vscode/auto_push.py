import hashlib
import subprocess
import time
from pathlib import Path


project_dir = Path(__file__).resolve().parent.parent
ignored_directories = {".git", ".venv", ".vscode", "__pycache__"}


def snapshot() -> dict[str, str]:
    files = {}
    for path in project_dir.rglob("*.py"):
        relative_path = path.relative_to(project_dir)
        if any(part in ignored_directories for part in relative_path.parts[:-1]):
            continue
        try:
            files[relative_path.as_posix()] = hashlib.sha256(path.read_bytes()).hexdigest()
        except FileNotFoundError:
            continue
    return files


def run_git(*arguments: str) -> subprocess.CompletedProcess[str]:
    result = subprocess.run(
        ["git", *arguments],
        cwd=project_dir,
        check=False,
        capture_output=True,
        text=True,
        encoding="utf-8",
    )
    if result.stdout:
        print(result.stdout.strip(), flush=True)
    if result.stderr:
        print(result.stderr.strip(), flush=True)
    if result.returncode:
        raise SystemExit(result.returncode)
    return result


def push_saved_files(paths: set[str]) -> None:
    if not paths:
        return

    changed_paths = sorted(paths)
    run_git("add", "-A", "--", *changed_paths)
    staged_changes = subprocess.run(
        ["git", "diff", "--cached", "--quiet", "--", *changed_paths],
        cwd=project_dir,
        check=False,
    )
    if staged_changes.returncode == 0:
        return
    if staged_changes.returncode != 1:
        raise SystemExit(staged_changes.returncode)

    names = ", ".join(sorted(Path(path).name for path in paths))
    run_git("commit", "--only", "-m", f"Save Python file: {names}", "--", *changed_paths)
    run_git("push", "origin", "HEAD")


def main() -> None:
    previous = snapshot()
    pending: set[str] = set()
    last_change = 0.0
    print("Auto-push watcher started for Python files.", flush=True)

    while True:
        time.sleep(0.5)
        current = snapshot()
        changed = {
            path
            for path in previous.keys() | current.keys()
            if previous.get(path) != current.get(path)
        }

        if changed:
            pending.update(changed)
            previous = current
            last_change = time.monotonic()

        if pending and time.monotonic() - last_change >= 1.0:
            stable = snapshot()
            changed_while_waiting = {
                path
                for path in previous.keys() | stable.keys()
                if previous.get(path) != stable.get(path)
            }
            if changed_while_waiting:
                pending.update(changed_while_waiting)
                previous = stable
                last_change = time.monotonic()
                continue

            paths_to_push = pending
            pending = set()
            push_saved_files(paths_to_push)
            previous = stable


if __name__ == "__main__":
    main()
