# Definian AI Integration Map

An interactive registry of every AI agent across the Definian product portfolio —
which product it belongs to, which surface it runs on, what model it uses, and
how far along it is.

## Views

**Products** — the hierarchy:
`Portfolio › Product › Application › Service › AI Agent`

**Agents** — the distinct-agent register. An agent deployed on five services is
one row here, not five, and each row lists the surfaces it is used on, grouped
by product. Click a surface to jump to it in the Products view.

Products currently mapped: **D2 Platform** and **Modernization Assessment**.

## Design

The map follows the D2 Platform design system as implemented in the
[ClientPortal](https://github.com/PremierInternational/ClientPortal) repo:

| Aspect | Source |
|---|---|
| Palette, status colors, chip recipe | `com/definian/ui/brand_colors.py` |
| Branded SVG icons | `resources/icons/dark_mode` |
| Icon slug resolution | `com/definian/ui/nav_icons.py` |
| Naming (Map, Errors, Validate, Dedupe, Reconcile, …) | `com/definian/main.py`, `com/definian/model/app_permissions.py` |

## Viewing

Open `definian-ai-map.html` in any browser — no setup required. Append
`#agents` to open straight to the agent register.

## Updating the map

1. Open `definian-ai-map.html`
2. Edit nodes using the UI (edits persist to browser local storage as you go)
3. **Save & Push** commits the regenerated file to GitHub (needs a PAT with repo
   write scope, entered under ⚙ and stored only in your browser), or
   **Export HTML** downloads it for you to commit by hand

## Working on the code

`src/app.jsx` is the canonical source; `definian-ai-map.html` is generated.

```bash
python tools/gen_icons.py    # re-inline the branded icons (only when the assets change)
python tools/build.py        # render app.jsx into definian-ai-map.html
```

`build.py` carries the tree already in the HTML forward, so rebuilding never
discards map edits. To replace it with the bundled starting map instead:

```bash
node tools/dump_initial_data.js <path-to-babel-standalone.js>   # refresh src/initial-data.json
python tools/build.py --reseed
```

## Tech stack

React 18 and Babel via CDN, compiled in the browser. No build step is required
to *run* the map, and no dependencies beyond a browser. The Python and Node
tools above are only for editing the source.
