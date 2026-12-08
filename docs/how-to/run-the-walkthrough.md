# Run the walkthrough

This guide serves the [walkthrough](../walkthrough/README.md) from isodia's reader, publishes it to
the Cloudflare deployment, and regenerates the publication when the diagram model changes.

You need an `isodia-mcp` checkout, Bun on `PATH`, and isodia's web app built once — `bun run build`
writes `dist/`, and the reader renders from it.

## 1. Serve it locally

The Bun server serves any publication in `ISODIA_WALKTHROUGHS_DIR` and renders the reader from the
built web app:

```sh
cd /path/to/isodia-mcp
bun run build                                   # once, writes dist/
PORT=4422 ISODIA_DB=/tmp/dj-walk.db ISODIA_URL=http://localhost:4422 \
  ISODIA_WALKTHROUGHS_DIR=/path/to/omp-diataxis-jevify/docs/walkthrough \
  bun src/server/index.ts
```

Then open:

- `http://localhost:4422/w/omp-diataxis-jevify-onboarding-v1` — the reader
- `.../w/omp-diataxis-jevify-onboarding-v1.md` — the Markdown form
- `...?step=freeze-first` — one step on its own

## 2. Publish to the Cloudflare reader

To publish it on the Cloudflare reader instead, copy the publication into the reader deployment's
`publications/` directory, add it to `SHA256SUMS`, and set `OG_IMAGES` for the step cards. Nothing here
deploys: the reader is a separate Worker and shipping changes to it is a deliberate release decision.

## 3. Regenerate after a model change

The publication is generated, not hand-edited: `prepare-walkthrough.ts` selects only the four published
views, attaches the icons they reference, and refuses a step that names a missing view or component.
That refusal is the check — a step pointing at a view or component the model no longer has fails
generation instead of publishing a tour that leads nowhere.

```sh
cd /path/to/isodia-mcp
bun scripts/prepare-walkthrough.ts \
  /path/to/omp-diataxis-jevify/docs/diagrams/omp-diataxis-jevify-onboarding.isoflow.json \
  docs/walkthrough/omp-diataxis-jevify-onboarding-v1.source.json \
  /tmp/omp-diataxis-jevify-onboarding-v1.json
```

`prepare-walkthrough.ts` refuses to overwrite an existing file, so write to a temporary path and move
it into place after reviewing it. Step cards for social previews come from
`bun scripts/render-walkthrough-cards.ts <publication.json> <outDir>`.

## What is public

Everything in the publication is public: only the four listed views and the step prose are included.
