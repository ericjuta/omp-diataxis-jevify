# Diagrams

Four isometric views of the repository, rendered with
[isodia](https://github.com/ericjuta/isodia-mcp). They were introduced in `v0.2.0` with this
documentation set; the refresh after `v0.3.1` added the `evals/` harness to the repository map. The
pictures describe the tree as of `e535df9` on `main`. The package layout is the part most likely to
move first, so the repository map goes stale first.

## Repository map

![Repository map: package, Python helper, vendored skill and verification regions](repository-map.png)

`package.json` declares the plugin; `SKILL.md` carries the method and links `reference.md`; both load
`diataxis_jevify.py`, which wraps `jevify.py` and its vendored siblings. The vendored references and
`skills/diataxis/` are an unmodified upstream copy (dotted edges). `tests/` imports the helper, `ci.yml`
runs the tests, and `setup.sh` copies the skills and runs the same suite. `evals/` imports the same
helper and scores it against a fixed labelled fixture; it sits outside the npm package, and the edge
from it into the helper loop is real, so the picture shows it rather than hiding it.

## Audit path

![Audit path: inventory, freeze, judge, verify, record](audit-path.png)

The order the guides use: `scan_docs` → `doc_units` → `deterministic_facts` → pick a rubric →
`jv.freeze` → `jv.states` → `jv.run` → `compass_consistency` → `audit_summary` → review inbox →
`jv.adjudicate`. The last node is the invariant: confirmation never grants edit authority.

## Where the docs live

![Documentation quadrants: router, tutorial, how-to, reference, explanation, diagrams and tour](docs-tree.png)

This set itself follows the framework: one router (`README.md` and this folder's index), one tutorial,
six how-to guides, three reference pages, one explanation, plus the diagrams and the walkthrough.

## Evidence chain

![Evidence chain: source hashes, extraction manifest, rendered states, run rows, flags, review inbox, adjudication](evidence-chain.png)

Every finding can be traced back: file SHA-256 and unit spans → extraction manifest → rendered states →
run rows with a receipt → flags → frozen excerpts in the inbox → a recorded decision. The dotted edge is
the point of the design — the chain ends at "no edit authority", not at a rewrite.

## Regenerating

The model is `omp-diataxis-jevify-onboarding.isoflow.json` and the views are stored in the isodia
project `omp-diataxis-jevify-onboarding`. A node that lands after the views were drawn is added with
`edit_diagram` (`add_item`, then `connect`) rather than a rebuild, which keeps every other tile where
it was: that is how `evals/` joined the repository map, at revision 12 of the stored project. Then
`render_diagram` every view at width 1600 as PNG and write the stored model with
`export_project standalone:false` — never the REST export, which embeds icon artwork. The stored model
keeps items, tiles and connectors only, so a re-render that changes routing or icons leaves the JSON
byte-identical.

The walkthrough in [`../walkthrough/`](../walkthrough/README.md) publishes the same model, so a model
change needs the publication re-prepared with `scripts/prepare-walkthrough.ts`.
