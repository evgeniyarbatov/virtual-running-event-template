# virtual-running-event-template

## What this is

Template for a virtual running event static site: a runner "travels" a
route (e.g. Exampleland Virtual Ultra) as logged runs accumulate distance.
Builds a static React site and deploys it to S3 via Terraform.

## Key files

- `config.json` — event metadata (title, story, polyline, distance).
- `terraform/variables.tf` — deployment target (region, S3 bucket).
- `site/public/log.json` — logged runs (date + distance) driving progress.
- `scripts/route.py`, `get_polyline.py`, `stats.py`, `get_point.py` — route
  setup tools (GPX, polyline, distance stats).
- `scripts/update.py` — recomputes total distance from `log.json`.
- `scripts/render_event.py` — renders `config.json` into site data.
- `scripts/check_event.py` — finds template leftovers and files that disagree (`make check`).
  In the template itself it always reports leftovers.

## How to run

```bash
make run
```

Runs the site's Vite dev server. Full setup (first time): `make setup`,
edit `terraform/variables.tf` and `config.json`, `make render`,
`cd site && npm install`, then `make run`. See README for the full
route-setup and deploy workflow (`make route`, `make update`, `make deploy`).

## Conventions / gotchas

- Python deps managed with `uv`; Makefile targets run via `uv run`.
- `START_POINT`/`FINISH_POINT`/`DISTANCE` are Makefile variables, edited
  directly (`DISTANCE` is auto-updated by `make update`).
- `make deploy` applies Terraform and uploads `site/dist` to S3.

## Design principles

- **An event is configuration.** A new event should need `config.json`, Makefile variables and Terraform variables, not code edits.
- **No event-specific content in code**, so fixes here can be copied to sites made from the template.
- **Static output:** progress is computed at build time and there is no server.

## Before you finish a change

- Search for functions, files, settings and dependencies the change left unused, and delete them. Don't comment code out.
- In the same commit, correct whatever the change made wrong in `README.md`, `docs/` and this file. Fix stale lines you come across.
- If the project's purpose or audience changed, rewrite the opening of `README.md` and this file, and propose a new GitHub description.
- Run the tests. The `upkeep` workflow also fails on broken doc links, documented `make` targets that don't exist, and unused Python code.
