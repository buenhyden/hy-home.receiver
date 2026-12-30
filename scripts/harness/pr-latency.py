#!/usr/bin/env python3
"""Split a PR's CI time by cause, after the fact, from the read-only GitHub API.

`pr-latency.py <PR>...` reads each PR's head commit, its workflow runs and their
jobs through `gh api` (GET only) and reports, per job: the wait for earlier
jobs (run created to job created), the runner queue (job created to started),
setup, install, cache, check and post steps, the unattributed rest and the wall
time. A phase with no observed step is null, never 0. With `--baseline-pr <PR>
--job-name <prefix>` it also sets each run's job of that name beside the same
job of the baseline PR; without them it reports only the split. It is an
explicit command that needs the network; no hook or CI job runs it. n counts
the workflow runs read, and nothing is called a p95.
"""

from typing import Any
import argparse
import json
import re
import subprocess
import sys
from datetime import datetime

PHASES = ("setup", "install", "cache", "check", "post")
SETUP = re.compile(r"^(set up|checkout|materialize)", re.IGNORECASE)
INSTALL = re.compile(r"install|toolchain|dependenc", re.IGNORECASE)
CACHE = re.compile(r"cache", re.IGNORECASE)
POST = re.compile(r"^(post |complete job)", re.IGNORECASE)


def _at(value: str | None) -> datetime | None:
    return datetime.fromisoformat(value) if value else None


def _span(start: str | None, end: str | None) -> int | None:
    a, b = _at(start), _at(end)
    return None if a is None or b is None else int((b - a).total_seconds())


def phase(name: str) -> str:
    """Classify a step by its name; anything not setup, install, cache or post is check."""
    if POST.search(name):
        return "post"
    if CACHE.search(name):
        return "cache"
    if INSTALL.search(name):
        return "install"
    if SETUP.search(name):
        return "setup"
    return "check"


def job_split(run: dict, job: dict) -> dict:
    """One job's times in seconds; an unobserved span is null, never 0."""
    split: dict[str, int | None] = dict.fromkeys(PHASES)
    for step in job.get("steps") or []:
        seconds = _span(step.get("started_at"), step.get("completed_at"))
        if step.get("conclusion") != "skipped" and seconds is not None:
            name = phase(step["name"])
            split[name] = (split[name] or 0) + seconds
    ran = _span(job.get("started_at"), job.get("completed_at"))
    return {
        "job": job["name"],
        "conclusion": job.get("conclusion"),
        "runner_labels": job.get("labels"),
        "wait_for_jobs_s": _span(run.get("created_at"), job.get("created_at")),
        "queue_s": _span(job.get("created_at"), job.get("started_at")),
        **{f"{p}_s": split[p] for p in PHASES},
        "unattributed_s": None
        if ran is None
        else ran - sum(v for v in split.values() if v),
        "run_s": ran,
        "wall_s": _span(job.get("created_at"), job.get("completed_at")),
    }


def run_split(run: dict, jobs: list[dict]) -> dict:
    ended = [j["completed_at"] for j in jobs if j.get("completed_at")]
    return {
        "workflow": run.get("name"),
        "event": run.get("event"),
        "attempt": run.get("run_attempt"),
        "conclusion": run.get("conclusion"),
        "wall_s": _span(run.get("created_at"), max(ended)) if ended else None,
        "jobs": [job_split(run, j) for j in jobs if j.get("conclusion") != "skipped"],
    }


def baseline(runs: list[dict], job: str, pr: int) -> dict:
    """The first job named `job` in the baseline PR's runs; KeyError if none."""
    for run in runs:
        for found in run["jobs"]:
            if found["job"].startswith(job):
                keys = ("run_s", "queue_s", "check_s")
                return {"pr": pr, "job": found["job"], **{k: found[k] for k in keys}}
    raise KeyError(f"PR {pr} has no job named {job!r}")


def compare(runs: list[dict], base: dict) -> list[dict]:
    """Each run's job of the baseline's name beside the baseline; one row per run."""
    rows = []
    for run in runs:
        for job in run["jobs"]:
            if job["job"] == base["job"]:
                delta = None if job["run_s"] is None or base["run_s"] is None else job["run_s"] - base["run_s"]  # fmt: skip
                rows.append(
                    {
                        "job": job["job"],
                        "attempt": run["attempt"],
                        "run_s": job["run_s"],
                        "queue_s": job["queue_s"],
                        "check_s": job["check_s"],
                        "baseline": base,
                        "run_delta_s": delta,
                    }
                )
    return rows


def _gh(*args: str) -> Any:
    out = subprocess.run(
        ["gh", *args], capture_output=True, text=True, timeout=60, check=True
    ).stdout
    return json.loads(out)


def collect(pr: int, repo: str) -> dict:
    view = _gh("pr", "view", str(pr), "--repo", repo, "--json", "headRefOid,files")
    sha = view["headRefOid"]
    runs = _gh("api", f"repos/{repo}/actions/runs?head_sha={sha}&per_page=100")
    out = []
    for run in runs["workflow_runs"]:
        jobs = _gh("api", f"repos/{repo}/actions/runs/{run['id']}/jobs?per_page=100")
        out.append(run_split(run, jobs["jobs"]))
    return {
        "pr": pr,
        "head": sha,
        "changed_files": len(view.get("files") or []),
        "runs": out,
        "n": len(out),
        "limits": "One observation per workflow run; change kinds and runner load differ; not a p95.",
    }


def report(
    prs: list[int], repo: str, baseline_pr: int | None = None, job: str | None = None
) -> list[dict]:
    out = [collect(pr, repo) for pr in prs]
    if baseline_pr is not None and job is not None:
        base = baseline(collect(baseline_pr, repo)["runs"], job, baseline_pr)
        for item in out:
            item["baseline_comparison"] = compare(item["runs"], base)
    return out


def main(argv: list[str]) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("prs", nargs="+", type=int)
    parser.add_argument("--repo", help="OWNER/NAME; default: this checkout's remote")
    parser.add_argument(
        "--baseline-pr", type=int, help="the PR whose job is the baseline"
    )
    parser.add_argument("--job-name", help="the job name prefix to compare")
    args = parser.parse_args(argv)
    if (args.baseline_pr is None) != (args.job_name is None):
        parser.error("--baseline-pr and --job-name go together")
    try:
        repo = (
            args.repo or _gh("repo", "view", "--json", "nameWithOwner")["nameWithOwner"]
        )
        found = report(args.prs, repo, args.baseline_pr, args.job_name)
    except (OSError, subprocess.SubprocessError, ValueError, KeyError) as error:
        print(json.dumps({"error": f"{type(error).__name__}: {error}"}))
        return 2
    print(json.dumps(found, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
