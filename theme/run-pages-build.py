#!/usr/bin/env python3
"""Build _site with the exact steps of deploy-pages.yml, without publishing.

One source of truth: the commands are read from the deploy workflow, up to the
"Configure Pages" step. Needs pyyaml and markdown==3.10. Run from a clean checkout.
"""
import os
import re
import subprocess
import sys
import tempfile
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[1]
workflow = yaml.safe_load((ROOT / ".github/workflows/deploy-pages.yml").read_text(encoding="utf-8"))
job = workflow["jobs"]["deploy"]
exports = Path(tempfile.mkdtemp()) / "env"
exports.touch()
env = {**os.environ, "GITHUB_REPOSITORY_OWNER": "marcelojfc", "GITHUB_REPOSITORY": "marcelojfc/manzo-ai",
       "GITHUB_ENV": str(exports), "GITHUB_OUTPUT": os.devnull, "GITHUB_STEP_SUMMARY": os.devnull}
for scope in (workflow, job):
    env.update({k: str(v) for k, v in (scope.get("env") or {}).items()})

for step in job["steps"]:
    if step.get("uses", "").startswith("actions/configure-pages"):
        print("PASS Pages build, not published")
        sys.exit(0)
    if "run" not in step or step["name"].startswith("Install Markdown"):
        continue
    env.update(line.split("=", 1) for line in exports.read_text().splitlines() if "=" in line)
    # macOS ships bash 3.2, which needs "(it)" for a case pattern inside $( ).
    command = re.sub(r"(\bin|;;) (\w\w)\)", r"\1 (\2)", step["run"])
    # Same strictness as GitHub Actions: stop at the first failing command.
    strict = ["-eo", "pipefail"] if step.get("shell") == "bash" else ["-e"]
    result = subprocess.run(["bash", *strict, "-c", command], cwd=ROOT, capture_output=True, text=True,
                            env={**env, **{k: str(v) for k, v in (step.get("env") or {}).items()}})
    print("PASS" if result.returncode == 0 else "FAIL", step["name"], flush=True)
    if result.returncode:
        sys.exit((result.stdout[-2000:] + result.stderr[-4000:]))
sys.exit("Configure Pages step not found")
