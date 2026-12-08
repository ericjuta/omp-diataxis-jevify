# Regenerate the diagrams

The four [diagram views](../diagrams/README.md) are rendered from one stored isodia project. This
guide re-renders them after an isodia change, adds a node to an existing view without a rebuild, and
checks whether the change touched the model or only its rendering.

## What you need first

- An isodia MCP server your session can call tools on. From an isodia checkout, start one and mount
  it; the tool names below are that server's MCP tools.

  ```sh
  PORT=4421 ISODIA_DB=/tmp/dj-diagrams.db ISODIA_URL=http://localhost:4421 bun src/server/index.ts
  ```

- The stored project `omp-diataxis-jevify-onboarding`. `list_projects` returns it with its id and
  current revision; pass the id as `project` to every call below.
- The model file [`omp-diataxis-jevify-onboarding.isoflow.json`](../diagrams/omp-diataxis-jevify-onboarding.isoflow.json),
  committed beside the pictures. It is the stored form of the project, so a fresh server gets the
  project with `import_project name: "omp-diataxis-jevify-onboarding"` and that file as `model`.

The four views and the file each one renders to:

| View | File |
|---|---|
| Repository map | `repository-map.png` |
| Audit path | `audit-path.png` |
| Where the docs live | `docs-tree.png` |
| Evidence chain | `evidence-chain.png` |

## 1. Add a node without a rebuild

`build_diagram` lays a view out from scratch, so it moves every tile. A node that lands after the
views were drawn is added in place instead, with `edit_diagram`, which applies its operations
atomically — if any operation fails, nothing is saved and the error names it.

Call `edit_diagram` with `project`, `view` and one batch of operations: `add_item` for the node, then
`connect` for its edges. `add_item` takes a `name`, an optional `icon` id from the bundled set
(`search_icons` answers to product names, and there are no vendor logos) and an optional `tile`.
Omit `tile` and the item takes the nearest free tile. `connect` takes `from`, `to` and an optional
`label`; it routes the edge and moves nothing.

That is how `evals/` joined the repository map: one `add_item` and its edges, at revision 12 of the
stored project, with every other tile where it was.

An item belongs to the project, not to one view. Two views sharing an id rename and re-icon each
other's nodes, so give a new id that no other view uses.

## 2. Re-render every view

Render each view with `render_diagram` at `format: "png"` and `width: 1600`, and write the returned
image block to its file from the table above. PNG is returned as image content, not text, so the
caller writes the bytes; through an eval bridge the reply names a path you resolve and copy. Write
straight over the existing file — a PNG is a rendering artefact, not a mergeable text file.

Re-render all four views even when you changed one: an unchanged view re-renders byte-identical, and
the views sharing one item list is what keeps the pictures consistent.

PNG only. SVG carries the icon artwork inline as base64, so it does not diff; a repository that
commits its pictures should not commit SVGs.

Open each PNG you replaced and look at it. Every tool call above succeeds on a picture with a
label under an icon or a node drawn with the wrong icon, so a passing call is not evidence that the
picture is right.

## 3. Write the stored model

`export_project` returns model JSON but writes no file, so the caller writes the reply. Export with
`standalone: false` and pretty-print it over `omp-diataxis-jevify-onboarding.isoflow.json`. The
stored model holds items, tiles and connectors only; `standalone: true` embeds the bundled icon
artwork of every icon the items use, so the file grows and stops diffing usefully.

Never write the file from isodia's REST export (`GET /api/projects/:id/export`). That route returns
the standalone form: pretty-printed lines collapse into one and the icon artwork is embedded. If it
happens, re-export through the MCP tool to restore the stored form.

## 4. Check what changed

`git diff --stat docs/diagrams` answers whether the model moved or only the rendering did.

- Only `*.png` changed: routing, icons or theme changed in isodia. The stored JSON stays
  byte-identical, because none of those are in it.
- The JSON changed too: items, tiles or connectors changed, which means a reader sees a different
  repository. Re-prepare the walkthrough, which publishes this same model, with the steps in
  [Run the walkthrough](run-the-walkthrough.md). Its generator refuses a step that names a missing
  view or component, so a removed or renamed node fails there rather than publishing a tour that
  leads nowhere.
