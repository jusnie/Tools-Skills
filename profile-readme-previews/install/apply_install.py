#!/usr/bin/env python3
"""One-shot installer for the Platane/snk contribution snake on jusnie/jusnie.

Run this ONLY after the user reconnects GitHub in Arena with write access.
Steps: push workflow -> trigger run -> wait for output branch -> embed in README.
"""
from __future__ import annotations

import base64
import json
import subprocess
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = "jusnie/jusnie"
OWNER = "jusnie"

README_SECTION = """
### 🐍 My contribution graph, eaten by a snake

<picture>
  <source
    media="(prefers-color-scheme: dark)"
    srcset="https://raw.githubusercontent.com/jusnie/jusnie/output/github-contribution-grid-snake-dark.svg"
  />
  <source
    media="(prefers-color-scheme: light)"
    srcset="https://raw.githubusercontent.com/jusnie/jusnie/output/github-contribution-grid-snake.svg"
  />
  <img
    alt="animated snake eating my GitHub contribution graph"
    src="https://raw.githubusercontent.com/jusnie/jusnie/output/github-contribution-grid-snake.svg"
  />
</picture>

*Refreshed automatically every day from my real public contributions.*
"""


def gh(*args: str, input: str | None = None) -> str:
    result = subprocess.run(
        ["gh", "api", *args],
        capture_output=True, text=True,
        input=input,
    )
    if result.returncode != 0:
        raise RuntimeError(f"gh api {' '.join(args[:4])} failed: {result.stderr.strip()}")
    return result.stdout


def put_file(path: str, local: Path, message: str, branch: str = "main") -> str:
    content = base64.b64encode(local.read_bytes()).decode()
    body: dict = {"message": message, "content": content, "branch": branch}
    # Existing files need their blob sha to overwrite.
    probe = subprocess.run(
        ["gh", "api", f"repos/{REPO}/contents/{path}?ref={branch}"],
        capture_output=True, text=True,
    )
    if probe.returncode == 0:
        body["sha"] = json.loads(probe.stdout)["sha"]
    payload = HERE / "payload.json"
    payload.write_text(json.dumps(body))
    out = gh("-X", "PUT", f"repos/{REPO}/contents/{path}", "--input", str(payload))
    return json.loads(out)["commit"]["sha"]


def main() -> int:
    workflow = HERE / "snake.yml"

    print("[1/4] Pushing .github/workflows/snake.yml …")
    put_file(".github/workflows/snake.yml", workflow,
             "Add contribution snake workflow (Platane/snk)")
    print("      workflow committed — the push itself triggers the first run")

    print("[2/4] Waiting for the output branch (Platane/snk run) …")
    deadline = time.time() + 420
    while time.time() < deadline:
        probe = subprocess.run(
            ["gh", "api", f"repos/{REPO}/contents/?ref=output"],
            capture_output=True, text=True,
        )
        if probe.returncode == 0:
            names = [item["name"] for item in json.loads(probe.stdout)]
            if "github-contribution-grid-snake.svg" in names:
                print(f"      output branch ready with: {', '.join(names)}")
                break
        time.sleep(15)
    else:
        print("      TIME OUT — check the Actions tab for a failed run", file=sys.stderr)
        return 1

    print("[3/4] Verifying the dark variant …")
    gh("repos", f"{REPO}/contents/github-contribution-grid-snake-dark.svg?ref=output")
    print("      dark SVG present")

    print("[4/4] Embedding the snake in the profile README (after GitHub stats) …")
    current = subprocess.run(
        ["gh", "api", f"repos/{REPO}/contents/README.md"],
        capture_output=True, text=True,
    )
    readme_sha = json.loads(current.stdout)["sha"]
    text = base64.b64decode(json.loads(current.stdout)["content"]).decode()
    marker = "## Find me online"
    if "github-contribution-grid-snake" in text:
        print("      README already embeds the snake — skipped")
    elif marker not in text:
        print(f"      ERROR: marker '{marker}' not found; insert the section manually",
              file=sys.stderr)
        return 1
    else:
        updated = text.replace(marker, README_SECTION.strip() + "\n\n" + marker)
        body = HERE / "readme-payload.json"
        body.write_text(json.dumps({
            "message": "Add contribution snake animation (Platane/snk)",
            "content": base64.b64encode(updated.encode()).decode(),
            "sha": readme_sha,
            "branch": "main",
        }))
        gh("-X", "PUT", f"repos/{REPO}/contents/README.md", "--input", str(body))
        print("      README updated")

    print("\nDONE. Snake is live on https://github.com/jusnie")
    return 0


if __name__ == "__main__":
    sys.exit(main())
