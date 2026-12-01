# Diagrams

Four isometric views of the repository, rendered with
[isodia](https://github.com/ericjuta/isodia-mcp). They ship with tag `v0.2.0`, the release that added
this documentation set. The package layout is the part most likely to move first, so the repository
map goes stale first.

## Repository map

![Repository map: package, Python helper, vendored skill and verification regions](repository-map.png)

`package.json` declares the plugin; `SKILL.md` carries the method and links `reference.md`; both load
`diataxis_jevify.py`, which wraps `jevify.py` and its vendored siblings. The vendored references and
`skills/diataxis/` are an unmodified upstream copy (dotted edges). `tests/` imports the helper, `ci.yml`
runs the tests, and `setup.sh` copies the skills and runs the same suite.

## Audit path

![Audit path: inventory, freeze, judge, verify, record](audit-path.png)

The order the guides use: `scan_docs` → `doc_units` → `deterministic_facts` → pick a rubric →
`jv.freeze` → `jv.states` → `jv.run` → `compass_consistency` → `audit_summary` → review inbox →
`jv.adjudicate`. The last node is the invariant: confirmation never grants edit authority.

## Where the docs live

![Documentation quadrants: router, tutorial, how-to, reference, explanation, diagrams and tour](docs-tree.png)

This set itself follows the framework: one router (`README.md` and this folder's index), one tutorial,
seven how-to guides, three reference pages, one explanation, plus the diagrams and the walkthrough.

## Evidence chain

![Evidence chain: source hashes, extraction manifest, rendered states, run rows, flags, review inbox, adjudication](evidence-chain.png)

Every verdict can be traced back: file SHA-256 and unit spans → extraction manifest → rendered states →
run rows with a receipt → flags → frozen excerpts in the inbox → a recorded decision. The dotted edge is
the point of the design — the chain ends at "no edit authority", not at a rewrite.

## Regenerating

The model is `omp-diataxis-jevify-onboarding.isoflow.json` and the views are stored in the isodia
project `omp-diataxis-jevify-onboarding`. To regenerate, rebuild each view with `build_diagram` (ids are
already unique per view), then `render_diagram` at width 1600 as PNG. The stored model keeps items,
tiles and connectors only, so a re-render that changes routing or icons leaves the JSON byte-identical.

The walkthrough in [`../walkthrough/`](../walkthrough/README.md) publishes the same model, so a model
change needs the publication re-prepared with `scripts/prepare-walkthrough.ts`.
