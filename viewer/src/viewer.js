// The MatCore viewer page (decision 0089 step 3): a record's graph on the left, its JSON and findings on the right.
// Bundled by esbuild into src/matcore/viewer/static/viewer.js (npm run build).
import { json } from '@codemirror/lang-json';
import { lintGutter, setDiagnostics } from '@codemirror/lint';
import { EditorSelection } from '@codemirror/state';
import { basicSetup, EditorView } from 'codemirror';
import cytoscape from 'cytoscape';
import dagre from 'cytoscape-dagre';

import { badges, graph } from './graph.js';
import { locate } from './locate.js';

cytoscape.use(dagre);

// The validator answers the calls of matcore.viewer.calls (examples, example, validate) and file: the local server of
// `matcore view`, or, on the site's page (marked with data-wheel), the package in a Web Worker through Pyodide (decision
// 0089, third amendment).
function server(name, arg) {
  const path = { examples: 'examples', example: `example/${arg}`, file: 'file', validate: 'validate' }[name];
  return fetch(`api/${path}`, name === 'validate' ? { method: 'POST', body: arg } : undefined)
    .then((r) => (r.ok ? r.json() : Promise.reject(new Error(`The viewer's server answered ${r.status} to ${path}.`))))
    .then((r) => (name === 'validate' ? r.findings : r));
}

function worker(wheel) {
  const w = new Worker(`worker.js?wheel=${encodeURIComponent(wheel)}`, { type: 'module' });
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

const wheel = document.documentElement.dataset.wheel;
const call = wheel ? worker(wheel) : server;

const $ = (id) => document.getElementById(id);
const status = (message) => { $('status').textContent = message; };
let name = 'record.json';
let findings = [];

const editor = new EditorView({ parent: $('editor'), extensions: [basicSetup, json(), lintGutter()] });
const text = () => editor.state.doc.toString();

/** Select and scroll to the part of the text a JSON pointer names. @param {string} pointer */
function show(pointer) {
  const { from, to } = locate(text(), pointer);
  editor.dispatch({ selection: EditorSelection.single(from, to), effects: EditorView.scrollIntoView(from, { y: 'center' }) });
  editor.focus();
}

const cy = cytoscape({
  container: $('graph'),
  style: [
    { selector: 'node', style: { label: 'data(text)', 'text-wrap': 'wrap', 'text-max-width': '180px',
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
    { selector: 'edge[label]', style: { label: 'data(label)', 'font-size': 9, 'text-rotation': 'autorotate',
      'text-background-color': '#fff', 'text-background-opacity': 1 } },
    { selector: 'edge[kind="structure"], edge[kind="settings"]', style: { 'line-style': 'dashed' } },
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
  cy.layout({ name: 'dagre', rankDir: 'LR', nodeSep: 20, rankSep: 60 }).run();
}

/** Validate the text, mark the findings in the editor and the list, and redraw the graph if the text is JSON. */
async function evaluate() {
  status('Evaluating…');
  const current = text();
  findings = await call('validate', current);
  editor.dispatch(setDiagnostics(editor.state, findings.map((f) => ({ ...locate(current, f.pointer),
    severity: f.severity, message: f.message, source: f.rule }))));
  $('findings').replaceChildren(...findings.map((f) => {
    const item = document.createElement('li');
    const link = document.createElement('button');
    link.type = 'button';
    link.className = `finding ${f.severity}`;
    link.textContent = `${f.severity}: ${f.message} (${f.pointer || 'the record'})`;
    link.onclick = () => show(f.pointer);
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

/** Put a record's text in the editor and evaluate it. @param {string} value the text. @param {string} file its name. */
function load(value, file) {
  name = file;
  editor.dispatch({ changes: { from: 0, to: editor.state.doc.length, insert: value } });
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
$('download').onclick = () => {
  const link = document.createElement('a');
  link.href = URL.createObjectURL(new Blob([text()], { type: 'application/json' }));
  link.download = name;
  link.click();
  URL.revokeObjectURL(link.href);
};

if (wheel) status('Loading the validator…');
Promise.all([call('examples'), call('file')]).then(([examples, opened]) => {
  $('examples').append(...examples.map((x) => new Option(x.title, x.name)));
  if (opened) return load(opened.text, opened.name);
  status('Choose an example or upload a record.');
}).catch(failed);
