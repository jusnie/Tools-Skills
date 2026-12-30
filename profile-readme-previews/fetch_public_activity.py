#!/usr/bin/env python3
"""Fetch public GitHub contribution and commit data for the README previews.

Only public data is requested. Persisted commit records contain no email
addresses, co-author trailers, or private repository information.
Requires GitHub CLI authentication for the public Events/Compare APIs.
"""
from __future__ import annotations

import concurrent.futures
import datetime as dt
import html
import json
import re
import subprocess
import tempfile
from collections import Counter
from pathlib import Path
from urllib.request import Request, urlopen

ROOT = Path(__file__).resolve().parent
DATA = ROOT / "data"
DATA.mkdir(exist_ok=True)
USER = "jusnie"
SOURCES = {
    "contributions": f"https://github.com/users/{USER}/contributions",
    "events": f"https://github.com/{USER}?tab=activity",
}


def run_gh(path: str) -> dict | list:
    result = subprocess.run(
        ["gh", "api", path], capture_output=True, text=True, timeout=45, check=False
    )
    if result.returncode:
        raise RuntimeError(result.stderr.strip() or f"gh api failed: {path}")
    return json.loads(result.stdout)



def fetch_contributions() -> tuple[list[dict], int]:
    request = Request(SOURCES["contributions"], headers={"User-Agent": "README-preview-generator/1.0"})
    with urlopen(request, timeout=45) as response:
        source = response.read().decode("utf-8", errors="replace")
    pattern = re.compile(
        r'<td\b[^>]*data-date="(\d{4}-\d{2}-\d{2})"[^>]*data-level="(\d)"[^>]*>\s*</td>\s*'
        r'<tool-tip\b[^>]*>(.*?)</tool-tip>',
        re.S,
    )
    days: list[dict] = []
    for date, level, tooltip in pattern.findall(source):
        plain = html.unescape(re.sub(r"<[^>]+>", "", tooltip)).strip()
        match = re.match(r"([\d,]+) contributions?", plain)
        count = int(match.group(1).replace(",", "")) if match else 0
        days.append({"date": date, "level": int(level), "count": count})
    if len(days) < 360:
        raise RuntimeError(f"Expected a yearly public calendar, received only {len(days)} days")
    days.sort(key=lambda day: day["date"])
    return days, sum(day["count"] for day in days)



def fetch_events() -> list[dict]:
    events: list[dict] = []
    # The public Events API caps this resource at 300 events / three pages.
    for page in (1, 2, 3):
        try:
            batch = run_gh(f"users/{USER}/events/public?per_page=100&page={page}")
        except RuntimeError:
            break
        if not isinstance(batch, list) or not batch:
            break
        events.extend(batch)
        if len(batch) < 100:
            break
    # Deduplicate defensively by event ID.
    return list({event["id"]: event for event in events}.values())



def commit_from_api(repo: str, sha: str, branch: str) -> dict | None:
    data = run_gh(f"repos/{repo}/commits/{sha}")
    return sanitize_commit(data, repo, branch)



def sanitize_commit(data: dict, repo: str, branch: str) -> dict | None:
    author = data.get("author") or {}
    # Only include commits explicitly linked to the requested public user.
    if author.get("login") != USER:
        return None
    sha = data["sha"]
    message = data.get("commit", {}).get("message", "").splitlines()[0]
    message = re.sub(r"\s+", " ", message).strip()
    return {
        "sha": sha,
        "short_sha": sha[:7],
        "message": message[:240],
        "date": data.get("commit", {}).get("author", {}).get("date", ""),
        "repo": repo,
        "repo_name": repo.split("/", 1)[-1],
        "branch": branch,
        "url": f"https://github.com/{repo}/commit/{sha}",
    }



def resolve_push(event: dict) -> list[dict]:
    repo = event["repo"]["name"]
    payload = event.get("payload", {})
    before = payload.get("before")
    head = payload.get("head")
    branch = payload.get("ref", "").removeprefix("refs/heads/")
    if not head:
        return []
    commits: list[dict] = []
    if before and re.fullmatch(r"[0-9a-f]{40}", before) and re.fullmatch(r"[0-9a-f]{40}", head):
        try:
            comparison = run_gh(f"repos/{repo}/compare/{before}...{head}")
            for item in comparison.get("commits", []):
                sanitized = sanitize_commit(item, repo, branch)
                if sanitized:
                    commits.append(sanitized)
            if commits:
                return commits
        except RuntimeError:
            pass
    try:
        sanitized = commit_from_api(repo, head, branch)
        return [sanitized] if sanitized else []
    except RuntimeError:
        return []



def main() -> None:
    print("Fetching public contribution calendar…")
    days, total = fetch_contributions()
    print(f"  {len(days)} days / {total} public contributions")

    print("Fetching public events…")
    events = fetch_events()
    pushes = sorted(
        (event for event in events if event.get("type") == "PushEvent"),
        key=lambda event: event.get("created_at", ""),
        reverse=True,
    )
    print(f"  {len(events)} events / {len(pushes)} pushes; resolving latest 36 pushes…")
    commits: list[dict] = []
    with concurrent.futures.ThreadPoolExecutor(max_workers=6) as pool:
        for resolved in pool.map(resolve_push, pushes[:36]):
            commits.extend(resolved)
    # Deduplicate commits shared by multiple push events, then keep recent 48.
    unique = {commit["sha"]: commit for commit in commits}
    recent = sorted(unique.values(), key=lambda commit: commit["date"], reverse=True)[:48]
    print(f"  {len(recent)} sanitized commits authored by @{USER}")

    dates = [event["created_at"][:10] for event in events if event.get("created_at")]
    payload = {
        "user": USER,
        "fetched_at": dt.datetime.now(dt.timezone.utc).isoformat(),
        "sources": SOURCES,
        "contributions": {
            "total": total,
            "days": days,
            "first_date": days[0]["date"],
            "last_date": days[-1]["date"],
            "note": "Public contribution calendar and public repository commits only; no private repository commit details are requested.",
        },
        "recent_commits": recent,
        "public_events_sample": {
            "count": len(events),
            "first_date": min(dates) if dates else None,
            "last_date": max(dates) if dates else None,
            "types": dict(Counter(event.get("type", "Unknown") for event in events)),
            "note": "Events API sample is capped at 300 public events; it is not used for the yearly grid.",
        },
    }
    output = DATA / "public-activity.json"
    output.write_text(json.dumps(payload, indent=2, ensure_ascii=False) + "\n")
    print(f"Saved {output}")


if __name__ == "__main__":
    main()
