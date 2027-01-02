# Snake quick-install guide

The animation everyone uses is [Platane/snk](https://github.com/Platane/snk). This kit installs it on a profile repo.

## What you need

- Write access to the profile repo (`<user>/<user>`).
- Repo setting *Actions → General → Workflow permissions → Read and write* (the action pushes an `output` branch).

## Three steps

1. Commit `snake.yml` to `.github/workflows/snake.yml` (or run `python3 apply_install.py` with a token that has `repo` + `workflow` scopes).
2. Trigger it: *Actions → Generate Snake Animation → Run workflow*, or just push. The push itself already triggers a run.
3. Embed the dark/light `<picture>` block from `../options/17-pure-snake.md` in the profile README.

The daily cron keeps the SVGs fresh forever; no manual regeneration.
