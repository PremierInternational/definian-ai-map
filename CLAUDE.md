# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

A **zero-dependency, standalone React app** for the AI Integration Map — a registry
of every AI agent across the Definian product portfolio. No package manager and no
server are needed to run it; React and Babel load from CDN and JSX compiles in the
browser.

## Running the App

Open `definian-ai-map.html` in any browser. Append `#agents` for the agent register.

## Architecture

- **`src/app.jsx`** — canonical source. Edit this.
- **`src/d2-icons.js`** — GENERATED. The D2 branded icon set, base64-inlined.
- **`src/initial-data.json`** — GENERATED. The bundled starting map, evaluated
  out of `app.jsx`'s `initialData`.
- **`definian-ai-map.html`** — GENERATED distribution artifact. What users open.

### Build

```bash
python tools/gen_icons.py                       # only when the branded assets change
python tools/build.py                           # app.jsx -> definian-ai-map.html
python tools/build.py --reseed                  # ...and replace the tree with initial-data.json
node tools/dump_initial_data.js <babel.js>      # refresh initial-data.json from app.jsx
```

`build.py` preserves the tree already in the HTML, so a rebuild never discards map
edits. `dump_initial_data.js` needs a copy of babel-standalone; fetch one from
`https://cdnjs.cloudflare.com/ajax/libs/babel-standalone/7.23.2/babel.min.js`.

### The other write path

The app can regenerate its own HTML in the browser: **Export HTML** downloads it,
**Save & Push** commits it to GitHub via the API. Both call `buildExportHTML()`,
which re-emits the page from `document.querySelector('script[type="text/babel"]')`.
That means **the babel block must stay self-contained** — no imports, no exports,
nothing that only works under a bundler. `PAGE_CSS` in `app.jsx` and `PAGE_CSS` in
`tools/build.py` must stay identical, or the file changes shape on first export.

## Data Model

Nodes form a tree of arbitrary depth:

```js
{ id, name, description, status, owner, nodeType, icon,
  model, buildType, githubRepo, dataInput, aiType, trainingRequired, children[] }
```

**Enums:**
- `status`: `"Completed"` | `"In Progress"` | `"Not Started"`
- `nodeType`: `"Portfolio"` | `"Product"` | `"Application"` | `"Service"` | `"Integration"` | `"AI Agent"`
- `buildType`: `"Local LLM API"` | `"Claude Project"` | `"Web LLM API"`

The grammar is `Portfolio › Product › Application › Service › AI Agent`, but
nesting is not enforced — `DEFAULT_CHILD_TYPE` only picks the likely type for a
new child.

**Agents dedupe by name.** The Agents view groups AI Agent nodes on a slugified
name, so the same agent reused on several services must be spelled identically
everywhere or it stops collapsing into one row.

`migrate()` runs on every load (local storage, bundled data, GitHub refresh) and
renames pre-D2 nodes — `Data Mapping` → `Map`, `Feature` → `Service`, and so on.
It is idempotent; add renames there rather than editing stored data.

## D2 Platform alignment

The design tracks the D2 system in the ClientPortal repo
(`C:\Demo\ClientPortal\ClientPortal`). When something looks off, check the source
rather than eyeballing it:

| Aspect | Source of truth |
|---|---|
| Palette, status colors, chip recipe | `com/definian/ui/brand_colors.py` |
| Branded SVG icons | `resources/icons/dark_mode` + `com/definian/ui/_icon_crops.json` |
| Icon slug resolution rules | `com/definian/ui/nav_icons.py` |
| Nav / service naming | `com/definian/main.py`, `com/definian/model/app_permissions.py` |

Colors come from the `D2` token object in `app.jsx` — don't hand-pick hexes.
Icons resolve the same way the portal's nav does: explicit `node.icon`, then the
node name via `ICON_ALIAS`, then a forgiving prefix match (gated at 8 characters
for the reason documented in `nav_icons.py`), then the node type's mark.

## Extending Fields

Add an entry to `EXTRA_FIELDS` and it appears in the forms, the node display, the
agent cards, and — with `filterable: true` — the filter bar:

```js
{ key: "priority", label: "Priority", type: "select", slug: "tips",
  options: ["—","High","Medium","Low"], defaultValue: "—", filterable: true }
```

`type` is `"select"` or `"text"`; `slug` names a D2 icon. These fields render for
`AI Agent` nodes only.

## Key Functions

- `updateNode` / `deleteNode` / `addChild` / `moveChild` — immutable tree edits
- `collectAgents(root)` — distinct agents with the ancestor path of each use
- `migrate(data)` — normalizes any older tree to the current shape
- `resolveIconSlug(node)` — the branded icon for a node
- `buildExportHTML(data)` — re-emits the whole page with the current tree
