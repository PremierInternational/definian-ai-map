/*
 * Write src/initial-data.json — the bundled map, evaluated out of src/app.jsx.
 *
 * `initialData` is authored as a JS literal inside app.jsx (that is where it is
 * readable and reviewable), but tools/build.py needs it as JSON to bake into
 * the standalone HTML. Rather than keep a second hand-maintained copy, this
 * evaluates the real thing: compile app.jsx with Babel, run it against stub
 * globals, and serialize the tree it produces.
 *
 *   node tools/dump_initial_data.js        # uses a cached Babel if present
 *   node tools/dump_initial_data.js <path-to-babel-standalone.js>
 *
 * Only needed when initialData changes; build.py otherwise carries the tree
 * already in the HTML forward.
 */
const fs = require("fs");
const path = require("path");
const vm = require("vm");

const REPO = path.dirname(__dirname);
const BABEL = process.argv[2] || path.join(REPO, "node_modules", "@babel", "standalone", "babel.js");

if (!fs.existsSync(BABEL)) {
  console.error("Babel standalone not found at " + BABEL + "\n" +
    "Pass a path, or fetch one:\n" +
    "  curl -o babel.js https://cdnjs.cloudflare.com/ajax/libs/babel-standalone/7.23.2/babel.min.js");
  process.exit(1);
}
const Babel = require(BABEL);

// Drop the mount call and expose the tree instead — everything above it is
// plain declarations that run fine without a DOM.
let src = fs.readFileSync(path.join(REPO, "src", "app.jsx"), "utf8")
  .replace(/ReactDOM\.createRoot[\s\S]*$/, "");
src += "\nmodule.exports = { initialData };\n";

const win = {};
vm.runInNewContext(fs.readFileSync(path.join(REPO, "src", "d2-icons.js"), "utf8"), { window: win });

const sandbox = {
  window: win, module: { exports: {} }, console,
  React: { Fragment: "Fragment", createElement: () => null, useState: () => [],
           useEffect: () => {}, useMemo: () => {}, useRef: () => {} },
  ReactDOM: { createRoot: () => ({ render: () => {} }) },
  document: { querySelector: () => ({ textContent: "" }), getElementById: () => ({}) },
  localStorage: { getItem: () => null, setItem: () => {}, removeItem: () => {} },
};
sandbox.globalThis = sandbox;
vm.runInNewContext(Babel.transform(src, { presets: ["react"], filename: "app.jsx" }).code,
                   sandbox, { filename: "app.jsx" });

const out = path.join(REPO, "src", "initial-data.json");
fs.writeFileSync(out, JSON.stringify(sandbox.module.exports.initialData, null, 2) + "\n", "utf8");
console.log("wrote " + out);
