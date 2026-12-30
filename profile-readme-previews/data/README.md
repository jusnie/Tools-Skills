# Public activity data

`public-activity.json` is the sanitized input for README designs 09–16.

## Sources

- **Yearly grid:** `https://github.com/users/jusnie/contributions` — GitHub's public contribution calendar.
- **Recent commits:** public GitHub Events, Compare, and Commit API endpoints for `jusnie`, resolved with GitHub CLI.

## Snapshot

- **878 public contributions** from **2025-12-28 through 2026-12-29**.
- **41 recent commits** explicitly authored by the public `jusnie` GitHub account.
- The Events API sample is capped and is **not** used for the yearly grid.

## Privacy and accuracy

- Only public endpoints are requested.
- Persisted commit records contain the SHA, first line of the message, date, public repository, branch, and public commit URL.
- Email addresses, co-author trailers, and full commit bodies are not persisted.
- The recent-commit list is a sample, not a complete history.
- The snake path is illustrative; grid cell levels and counts come from the public calendar.
- Regenerate with `python3 fetch_public_activity.py` before rendering to refresh the snapshot.
