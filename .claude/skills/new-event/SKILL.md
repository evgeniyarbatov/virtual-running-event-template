---
name: new-event
description: Turn a copy of this template into a real virtual running event, from route and story to a checked local preview.
argument-hint: "<start> to <finish>, dates, domain"
disable-model-invocation: true
---

Work in a copy of the template, not in the template repo itself. If `git remote -v` shows the template, stop and say so.

1. Collect the start and finish places, event dates, title, story, and the S3 bucket (it must match the site's domain). Ask once for everything missing. Don't invent a story.
2. Look up coordinates for both places and set `START_POINT` and `FINISH_POINT` in the Makefile. Run `make route stats polyline`. The route follows roads for cars: tell the user its length, and that ferries or detours can make it odd.
3. Fill in:
   - `config.json`: every `event_*` field. Copy the polyline with a script; never print it.
   - `site/public/metadata.json`: `total_distance` from `output/summary.json`, both point names, and the start and finish times as Unix seconds.
   - `terraform/variables.tf`: region and bucket.
   - `terraform/terraform.tf`: the state `key`. It must be unique to this event; sharing it makes one event's deploy replace another's site.
   - `site/index.html`: title and description.
4. Run `make render update`, then `make check` until it reports that the files agree, then `make test`.
5. Build the site with `make build` and offer a preview with `make run`.
6. Never run `make deploy` yourself: it applies Terraform without asking. Give the user the command and the bucket it will write to.

Arguments: $ARGUMENTS
