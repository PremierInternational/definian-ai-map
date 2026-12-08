"""Render src/app.jsx into definian-ai-map.html, the standalone artifact.

The HTML is a thin shell: React + Babel from CDN, the D2 page CSS, three
window globals (the tree, the branded icons, the logo), and src/app.jsx
verbatim inside a <script type="text/babel"> block. The app's own
"Export HTML" / "Save & Push" buttons rebuild exactly this shape from the
running page, so the two paths stay in sync.

    python tools/gen_icons.py         # only when the branded asset set changes
    python tools/build.py             # keeps the tree already in the HTML
    python tools/build.py --reseed    # replaces it with src/initial-data.json
                                      # (regenerate that with tools/dump_initial_data.js)
"""
import json
import os
import re
import sys

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
APP = os.path.join(REPO, "src", "app.jsx")
ICONS = os.path.join(REPO, "src", "d2-icons.js")
SEED = os.path.join(REPO, "src", "initial-data.json")
OUT = os.path.join(REPO, "definian-ai-map.html")

# Kept byte-identical to PAGE_CSS in src/app.jsx: the app re-emits the page from
# its own copy on export, so a drift here would show up as the file changing
# shape the first time someone clicks Export.
PAGE_CSS = (
    "*{box-sizing:border-box;margin:0;padding:0;}"
    "body{background:#000500;font-family:'Roboto','Helvetica Neue',Arial,sans-serif;"
    "min-height:100vh;padding:28px;}"
    "select,input,button{font-family:'Roboto','Helvetica Neue',Arial,sans-serif;}"
    "select option{background:#0C0C0C;color:#fff;}"
    "::-webkit-scrollbar{width:10px;height:10px;}"
    "::-webkit-scrollbar-track{background:#0C0C0C;}"
    "::-webkit-scrollbar-thumb{background:#717070;border-radius:5px;}"
)

TEMPLATE = """<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8"/>
  <meta name="viewport" content="width=device-width, initial-scale=1.0"/>
  <title>D2 \u00b7 AI Integration Map</title>
  <link href="https://fonts.googleapis.com/css2?family=Titillium+Web:wght@400;600;700;900&family=Roboto:wght@300;400;500;700&display=swap" rel="stylesheet"/>
  <script src="https://cdnjs.cloudflare.com/ajax/libs/react/18.2.0/umd/react.production.min.js"></script>
  <script src="https://cdnjs.cloudflare.com/ajax/libs/react-dom/18.2.0/umd/react-dom.production.min.js"></script>
  <script src="https://cdnjs.cloudflare.com/ajax/libs/babel-standalone/7.23.2/babel.min.js"></script>
  <style>%(css)s</style>
</head>
<body>
  <div id="root"></div>
  <script>window.__INITIAL_DATA__=%(data)s;</script>
%(icons)s
  <script type="text/babel">%(app)s</script>
</body>
</html>
"""


def read(path):
    with open(path, encoding="utf-8") as fh:
        return fh.read()


def extract_initial_data():
    """Carry the CURRENT tree forward.

    The map is edited in the browser and saved back into this file, so the
    committed HTML -- not app.jsx's `initialData` -- is the live data. Only a
    file with no tree in it yet (or one that predates the icon registry) falls
    back to the bundled map, which the app builds from `initialData` at runtime.
    """
    if not os.path.exists(OUT):
        return None
    m = re.search(r"window\.__INITIAL_DATA__\s*=\s*([\s\S]*?);\s*</script>", read(OUT))
    if not m:
        return None
    try:
        return json.loads(m.group(1))
    except ValueError:
        return None


def main():
    app = read(APP)
    icons = read(ICONS).strip()
    reseed = "--reseed" in sys.argv
    data = None if reseed else extract_initial_data()
    if data is None:
        # Either --reseed, or nothing usable in the existing file. Fall back to
        # the bundled map, which tools/dump_initial_data.js evaluates out of
        # app.jsx so the two can never disagree.
        print("seeding from %s" % os.path.basename(SEED))
        data = json.loads(read(SEED))
    # migrate() in the app renames pre-D2 nodes on load, so an older tree here
    # is fine; it is normalized before first paint.
    data_js = json.dumps(data, ensure_ascii=False, indent=2)

    html = TEMPLATE % {
        "css": PAGE_CSS,
        "data": data_js,
        "icons": "  <script>%s</script>" % icons,
        "app": app,
    }
    with open(OUT, "w", encoding="utf-8", newline="\n") as fh:
        fh.write(html)
    print("wrote %s (%.1f KB)" % (OUT, os.path.getsize(OUT) / 1024.0))


if __name__ == "__main__":
    main()
