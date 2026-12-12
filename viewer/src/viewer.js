// The MatCore viewer (decision 0089 step 3 and fourth amendment): a record's graph in a narrow column on the left, its
// JSON and findings on the right, built inside the page's element #mc-viewer, so that the package's own page and the
// site's page hold the same interface. Bundled by esbuild into src/matcore/viewer/static/viewer.js (npm run build).
import { json } from '@codemirror/lang-json';
import { foldedRanges, foldEffect, unfoldEffect } from '@codemirror/language';
import { lintGutter, setDiagnostics } from '@codemirror/lint';
import { EditorSelection, StateEffect, StateField } from '@codemirror/state';
import { Decoration } from '@codemirror/view';
import { basicSetup, EditorView } from 'codemirror';
import cytoscape from 'cytoscape';
import dagre from 'cytoscape-dagre';

import { badges, graph } from './graph.js';
import { locate } from './locate.js';
import { keys, sectionFolds } from './outline.js';

cytoscape.use(dagre);

// The validator answers the calls of matcore.viewer.calls (examples, example, validate) and file: the local server of
// `matcore view`, or, on the site, where site.json beside this script names the wheel, the package in a Web Worker
// through Pyodide (decision 0089, third and fourth amendments).
function server(name, arg) {
  const path = { examples: 'examples', example: `example/${arg}`, file: 'file', validate: 'validate' }[name];
  return fetch(`api/${path}`, name === 'validate' ? { method: 'POST', body: arg } : undefined)
    .then((r) => (r.ok ? r.json() : Promise.reject(new Error(`The viewer's server answered ${r.status} to ${path}.`))))
    .then((r) => (name === 'validate' ? r.findings : r));
}

function worker(wheel) {
  const w = new Worker(new URL(`worker.js?wheel=${encodeURIComponent(wheel)}`, import.meta.url), { type: 'module' });
  const pending = new Map();
  let next = 0;
  let failed;
  w.onmessage = ({ data: { id, result, error } }) => {
    const p = pending.get(id);
    pending.delete(id);
    if (error === undefined) p.resolve(result);
    else p.reject(new Error(error));
  };
  w.onerror = () => {
    failed = new Error('The validator could not be loaded; it needs Pyodide from cdn.jsdelivr.net.');
    for (const p of pending.values()) p.reject(failed);
    pending.clear();
  };
  return (name, arg) => {
    if (name === 'file') return Promise.resolve(null);
    if (failed) return Promise.reject(failed);
    return new Promise((resolve, reject) => {
      pending.set(next, { resolve, reject });
      w.postMessage({ id: next++, name, arg });
    });
  };
}

// GitHub Pages lets a browser keep site.json for ten minutes; a package release replaces the wheel it names.
const site = await fetch(new URL('site.json', import.meta.url), { cache: 'no-cache' }).then((r) => (r.ok ? r.json() : undefined), () => undefined);
const call = site ? worker(site.wheel) : server;

const root = document.getElementById('mc-viewer');
root.innerHTML = `
  <div class="mc-toolbar">
    <label>Example <select id="examples"><option value="">Choose…</option></select></label>
    <label class="button">Upload <input id="upload" type="file" accept=".json,application/json" hidden></label>
    <button id="evaluate" type="button">Evaluate</button>
    <button id="save" type="button">Save</button>
    <span id="status" role="status"></span>
  </div>
  <div class="mc-panes">
    <section class="mc-left">
      <p class="mc-hint">Click on graph elements to navigate JSON.</p>
      <div id="graph" aria-label="Record graph"></div>
      <dl class="mc-legend" aria-label="Legend">
        <dt><span class="node dataset"></span></dt><dd>Dataset (minimal)</dd>
        <dt><span class="node structure"></span></dt><dd>Structure</dd>
        <dt><span class="node computation"></span></dt><dd>Computation (method · task)</dd>
        <dt><span class="node settings"></span></dt><dd>Settings block of a method section</dd>
        <dt><span class="node external"></span></dt><dd>Outside dataset named as an input</dd>
        <dt><span class="edge input"></span></dt><dd>Input, labelled with its role</dd>
        <dt><span class="edge link"></span></dt><dd>Structure of the dataset, structure used, settings applied</dd>
        <dt><span class="node error"></span></dt><dd>Has errors (✖ count)</dd>
        <dt><span class="node warning"></span></dt><dd>Has warnings (⚠ count); ℹ counts notes</dd>
      </dl>
    </section>
    <section class="mc-record">
      <div id="editor" aria-label="Record JSON"></div>
      <ol id="findings" aria-label="Findings"></ol>
    </section>
  </div>`;

const $ = (id) => document.getElementById(id);
const status = (message) => { $('status').textContent = message; };
let name = 'record.json';
let findings = [];
// Where Save writes (decision 0090, fourth amendment): FILE of `matcore view FILE` through the local server, with the
// token it gave this page; a file opened with the browser's picker, through its handle; else a downloaded copy.
let target = { kind: 'copy' };

// Keys marked as the standard's (black) or the record's own (purple), recomputed on each evaluation and
// carried through edits in between.
const setKeys = StateEffect.define();
const keyMarks = StateField.define({
  create: () => Decoration.none,
  update: (marks, tr) => tr.effects.reduce((m, e) => (e.is(setKeys) ? e.value : m), marks.map(tr.changes)),
  provide: (field) => EditorView.decorations.from(field),
});
const mark = { true: Decoration.mark({ class: 'mc-key' }), false: Decoration.mark({ class: 'mc-key mc-own' }) };

const editor = new EditorView({ parent: $('editor'), extensions: [basicSetup, json(), lintGutter(), keyMarks] });
const text = () => editor.state.doc.toString();

/**
 * Unfold, put the cursor at and scroll to the part of the text a JSON pointer names. The cursor selects nothing: a
 * selection would make the editor highlight every other occurrence of the same text, e.g. every {.
 * @param {string} pointer the JSON pointer. @param {boolean} [atKey] go to a property's key whatever its value.
 */
function show(pointer, atKey) {
  const { from } = locate(text(), pointer, atKey);
  const folded = [];
  foldedRanges(editor.state).between(0, editor.state.doc.length, (a, b) => { if (a <= from && from <= b) folded.push({ from: a, to: b }); });
  editor.dispatch({ selection: EditorSelection.cursor(from),
    effects: [...folded.map((r) => unfoldEffect.of(r)), EditorView.scrollIntoView(from, { y: 'center' })] });
  editor.focus();
}

const cy = cytoscape({
  container: $('graph'),
  style: [
    { selector: 'node', style: { label: 'data(text)', 'text-wrap': 'wrap', 'text-max-width': '150px',
      'text-valign': 'center', 'font-size': 11,
      shape: 'round-rectangle', width: 'label', height: 'label', padding: '8px', color: '#404040',
      'background-color': '#fff', 'border-width': 1, 'border-color': '#404040' } },
    { selector: 'node[kind="dataset"]', style: { 'background-color': '#404040', color: '#fff' } },
    { selector: 'node[kind="structure"]', style: { 'background-color': '#A4BCE7' } },
    { selector: 'node[kind="computation"]', style: { 'background-color': '#D9B266' } },
    { selector: 'node[kind="external"]', style: { 'border-style': 'dashed' } },
    { selector: 'node[severity="warning"]', style: { 'border-width': 3, 'border-color': '#7F5F22' } },
    { selector: 'node[severity="error"]', style: { 'border-width': 3, 'border-color': '#C62828' } },
    { selector: 'edge', style: { 'curve-style': 'bezier', 'target-arrow-shape': 'triangle', width: 1,
      'line-color': '#888', 'target-arrow-color': '#888' } },
    { selector: 'edge[label]', style: { label: 'data(label)', 'font-size': 10,
      'text-background-color': '#fff', 'text-background-opacity': 1 } },
    { selector: 'edge[kind!="input"]', style: { 'line-style': 'dashed' } },
  ],
});
cy.on('tap', 'node', (e) => show(e.target.data('pointer')));

/** Redraw the graph of a record, each node showing its findings. @param {*} record the parsed record. */
function draw(record) {
  const g = graph(record);
  const counts = badges(g.nodes, findings);
  cy.elements().remove();
  cy.add([
    ...g.nodes.map((n) => {
      const c = counts.get(n.id);
      const badge = c && [c.error && `✖ ${c.error}`, c.warning && `⚠ ${c.warning}`, c.info && `ℹ ${c.info}`].filter(Boolean);
      return { data: { ...n, text: [n.label, n.detail, badge?.join('  ')].filter(Boolean).join('\n'),
        severity: c?.error ? 'error' : c?.warning ? 'warning' : undefined } };
    }),
    ...g.edges.map((e, i) => ({ data: { id: `edge${i}`, ...e } })),
  ]);
  cy.layout({ name: 'dagre', rankDir: 'TB', nodeSep: 15, rankSep: 40, fit: false }).run();
  // Shrunk to fit the pane's width, but never below 80% so the text stays readable, and never enlarged; the top of the
  // graph at the top of its pane, centred across. A graph larger than the pane is dragged to pan.
  const box = cy.elements().boundingBox();
  const zoom = Math.min(1, Math.max(0.8, (cy.width() - 24) / box.w));
  cy.zoom(zoom);
  cy.pan({ x: (cy.width() - box.w * zoom) / 2 - box.x1 * zoom, y: 12 - box.y1 * zoom });
}

// A finding about a name itself (an unexpected one) is marked at its key, not at its value.
const aboutName = (f) => f.rule === 'JSON Schema: additionalProperties';

/** Validate the text, mark the findings in the editor and the list, and redraw the graph if the text is JSON. */
async function evaluate() {
  status('Evaluating…');
  const current = text();
  findings = await call('validate', current);
  editor.dispatch(setDiagnostics(editor.state, findings.map((f) => ({ ...locate(current, f.pointer, aboutName(f)),
    severity: f.severity, message: f.message, source: f.rule }))));
  editor.dispatch({ effects: setKeys.of(Decoration.set(keys(current, findings).map((k) => mark[k.standard].range(k.from, k.to)))) });
  $('findings').replaceChildren(...findings.map((f) => {
    const item = document.createElement('li');
    const link = document.createElement('button');
    link.type = 'button';
    link.className = `finding ${f.severity}`;
    link.textContent = `${f.severity}: ${f.message} (${f.pointer || 'the record'})`;
    link.onclick = () => show(f.pointer, aboutName(f));
    item.append(link);
    return item;
  }));
  try {
    draw(JSON.parse(current));
  } catch {
    // Text that is not JSON keeps the last graph; the parse error is among the findings.
  }
  const n = (severity) => findings.filter((f) => f.severity === severity).length;
  status(findings.length ? `${n('error')} errors, ${n('warning')} warnings, ${n('info')} notes` : 'No findings');
}

/**
 * Put a record's text in the editor and evaluate it.
 * @param {string} value the text. @param {string} file its name. @param {object} [where] where Save writes it.
 */
function load(value, file, where = { kind: 'copy' }) {
  name = file;
  target = where;
  editor.dispatch({ changes: { from: 0, to: editor.state.doc.length, insert: value } });
  editor.dispatch({ effects: sectionFolds(value).map((r) => foldEffect.of(r)) });
  return evaluate();
}

const failed = (e) => status(e.message);
$('evaluate').onclick = () => evaluate().catch(failed);
$('examples').onchange = (e) => {
  const example = e.target.value;
  if (example) call('example', example).then((r) => load(JSON.stringify(r, null, 2), `${example}.json`)).catch(failed);
};
$('upload').onchange = async (e) => {
  const [file] = e.target.files;
  e.target.value = '';
  if (file) load(await file.text(), file.name).catch(failed);
};
// Where the browser has the File System Access API's picker (Chrome, Edge), Upload opens the file through it, so that
// Save can write back to the same file; elsewhere the plain file input gives only the file's contents.
if ('showOpenFilePicker' in window) {
  $('upload').parentElement.onclick = async (e) => {
    e.preventDefault();
    let handle;
    try {
      [handle] = await window.showOpenFilePicker({ types: [{ description: 'MatCore record', accept: { 'application/json': ['.json'] } }] });
    } catch (error) {
      if (error.name !== 'AbortError') failed(error);
      return;
    }
    const file = await handle.getFile();
    load(await file.text(), file.name, { kind: 'handle', handle }).catch(failed);
  };
}

/** Write the editor's text where it came from, whatever its findings, or else offer a copy as a download. */
async function save() {
  const value = text();
  if (target.kind === 'server') {
    const r = await fetch('api/save', { method: 'POST', body: value,
      headers: { 'Content-Type': 'application/json', 'X-MatCore-Token': target.token } });
    if (!r.ok) throw new Error(`The viewer's server did not save ${name} (${r.status}).`);
  } else if (target.kind === 'handle') {
    const writable = await target.handle.createWritable(); // the browser asks the person's permission the first time
    await writable.write(value);
    await writable.close();
  } else {
    const link = document.createElement('a');
    link.href = URL.createObjectURL(new Blob([value], { type: 'application/json' }));
    link.download = name;
    link.click();
    URL.revokeObjectURL(link.href);
    status(`This record has no file to write back to; a copy named ${name} was downloaded.`);
    return;
  }
  status(`Saved to ${name}.`);
}
$('save').onclick = () => save().catch(failed);

if (site) status('Loading the validator…');
Promise.all([call('examples'), call('file')]).then(([examples, opened]) => {
  $('examples').append(...examples.map((x) => new Option(x.title, x.name)));
  if (opened) return load(opened.text, opened.name, { kind: 'server', token: opened.token });
  status('Choose an example or upload a record.');
}).catch(failed);
