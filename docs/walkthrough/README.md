# Walkthrough

A seven-step guided tour of the audit path, published with isodia's walkthrough reader. Each step
opens one of the [diagram views](../diagrams/README.md) and focuses a single component.

| File | Role |
|---|---|
| `omp-diataxis-jevify-onboarding-v1.json` | the publication: validated model snapshot plus the steps |
| `omp-diataxis-jevify-onboarding-v1.source.json` | the authored manifest (title, article URL, published views, steps) the publication was prepared from |

The publication is generated, not hand-edited: `prepare-walkthrough.ts` selects only the four published
views, attaches the icons they reference, and refuses a step that names a missing view or component.

## Steps

1. One plugin, two skills, one helper — repository map, focused on `SKILL.md`
2. Pick one rubric, not a vibe — audit path, focused on the rubric choice
3. Freeze the wording before any scoring — audit path, focused on `jv.freeze`
4. Settle what a rule already decides — audit path, focused on `deterministic_facts`
5. Confirm every flag in the source — evidence chain, focused on the review inbox
6. Scores never authorize edits — evidence chain, focused on `grants_authority`
7. Find the document for your job — docs tree, focused on `docs/README.md`

## Read it locally

The Bun server serves any publication in `ISODIA_WALKTHROUGHS_DIR` and renders the reader from the
built web app:

```sh
cd /path/to/isodia-mcp
bun run build                                   # once, writes dist/
PORT=4422 ISODIA_DB=/tmp/dj-walk.db ISODIA_URL=http://localhost:4422 \
  ISODIA_WALKTHROUGHS_DIR=/path/to/omp-diataxis-jevify/docs/walkthrough \
  bun src/server/index.ts
```

Then open `http://localhost:4422/w/omp-diataxis-jevify-onboarding-v1`, and
`.../w/omp-diataxis-jevify-onboarding-v1.md` for the Markdown form. A single step is
`...?step=freeze-first`.

To publish it on the Cloudflare reader instead, copy the publication into the reader deployment's
`publications/` directory, add it to `SHA256SUMS`, and set `OG_IMAGES` for the step cards. Nothing here
deploys: the reader is a separate Worker and shipping changes to it is a deliberate release decision.

## Regenerate after a model change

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

Everything in the publication is public: only the four listed views and the step prose are included.
