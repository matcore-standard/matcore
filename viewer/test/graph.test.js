// The viewer's left panel: a record's main parts and how they connect, for navigation (decision 0089 step 3).
import assert from 'node:assert/strict';
import { readFileSync, readdirSync } from 'node:fs';
import { test } from 'node:test';

import { badges, graph } from '../src/graph.js';

const EXAMPLES = new URL('../../src/matcore/examples/', import.meta.url);
const example = (name) => JSON.parse(readFileSync(new URL(`${name}.json`, EXAMPLES), 'utf8'));
const ids = (g, kind) => g.nodes.filter((n) => n.kind === kind).map((n) => n.id);
const edge = (g, source, target) => g.edges.find((e) => e.source === source && e.target === target);

test('each structure, computation and settings block is a node pointing at its place in the JSON', () => {
  const g = graph(example('md-thermal-conductivity-cu'));
  assert.deepEqual(ids(g, 'dataset'), ['dataset']);
  assert.deepEqual(ids(g, 'structure'), ['structure:cu-fcc']);
  assert.deepEqual(ids(g, 'computation'), ['computation:eam-cu', 'computation:gk-md', 'computation:green-kubo']);
  assert.deepEqual(ids(g, 'settings'), ['settings:pim/0', 'settings:ps/0', 'settings:derived/0']);
  const md = g.nodes.find((n) => n.id === 'computation:gk-md');
  assert.deepEqual(md, { id: 'computation:gk-md', kind: 'computation', label: 'gk-md', detail: 'PS · Dynamics',
    pointer: '/minimal/computation/1' });
  assert.equal(g.nodes.find((n) => n.id === 'settings:ps/0').pointer, '/ps/settings/0');
  assert.equal(g.nodes.find((n) => n.id === 'dataset').label,
    example('md-thermal-conductivity-cu').minimal.title);
});

test('an input is an edge from its source, labelled with its role', () => {
  const g = graph(example('md-thermal-conductivity-cu'));
  assert.equal(edge(g, 'computation:eam-cu', 'computation:gk-md').label, 'Interaction model');
  assert.equal(edge(g, 'computation:gk-md', 'computation:green-kubo').label, 'Source data');
});

test('a structure links to the computations that name it, a settings block to the computations it describes', () => {
  const g = graph(example('md-thermal-conductivity-cu'));
  assert.equal(edge(g, 'structure:cu-fcc', 'computation:gk-md').kind, 'structure');
  assert.equal(edge(g, 'settings:ps/0', 'computation:gk-md').kind, 'settings');
  assert.equal(edge(g, 'structure:cu-fcc', 'computation:eam-cu'), undefined);
});

test('an outside dataset is one node, however many inputs name it', () => {
  const g = graph(example('raman-database'));
  const uri = 'http://phonondb.mtl.kyoto-u.ac.jp/';
  assert.deepEqual(ids(g, 'external'), [`external:${uri}`, 'external:https://materialsproject.org']);
  assert.equal(edge(g, `external:${uri}`, 'computation:dielectric').label, 'Initial configuration');
  assert.equal(edge(g, `external:${uri}`, 'computation:gamma-modes').label, 'Source data');
  assert.equal(g.nodes.find((n) => n.id === `external:${uri}`).pointer, '/minimal/computation/0/input/0');
});

test('an input naming a computation in another dataset says which one', () => {
  const r = example('pim-training-si-gap');
  r.minimal.computation[1].input[0] = { 'computation-label': 'dft', dataset: 'https://doi.org/10.1/x', role: 'Training data' };
  assert.equal(edge(graph(r), 'external:https://doi.org/10.1/x', 'computation:gap-fit').label, 'Training data (dft)');
});

test('every bundled example gives a graph whose edges join its own nodes', () => {
  for (const file of readdirSync(EXAMPLES).filter((f) => f.endsWith('.json'))) {
    const g = graph(example(file.slice(0, -5)));
    const known = new Set(g.nodes.map((n) => n.id));
    assert.ok(g.edges.length > 0, file);
    for (const e of g.edges) assert.ok(known.has(e.source) && known.has(e.target), `${file}: ${e.source} -> ${e.target}`);
  }
});

test('a record being edited never breaks the graph: a missing label, a wrong type or a dangling reference is skipped',
  () => {
    for (const value of [null, 3, 'text', [], {}, { minimal: null }, { minimal: { computation: 'x' } }]) {
      assert.deepEqual(graph(value).edges, [], JSON.stringify(value));
    }
    const r = example('md-thermal-conductivity-cu');
    r.minimal.computation[1].input[0]['computation-label'] = 'no-such-computation';
    delete r.minimal.computation[2].label;
    r.ps.settings[0]['computation-label'] = 'gk-md';
    const g = graph(r);
    assert.equal(edge(g, 'computation:no-such-computation', 'computation:gk-md'), undefined);
    assert.deepEqual(ids(g, 'computation'), ['computation:eam-cu', 'computation:gk-md']);
    assert.equal(edge(g, 'settings:ps/0', 'computation:gk-md'), undefined);
  });

test('a label given twice is one node, the first, since the drawing needs unique ids', () => {
  const g = graph({ minimal: { computation: [{ label: 'a', method: 'DFT' }, { label: 'a', method: 'PS' },
    { label: 'undefined' }, { label: 'b', input: [{ role: 'Source data' }] }] } });
  assert.deepEqual(g.nodes.filter((n) => n.id === 'computation:a').map((n) => n.detail), ['DFT']);
  assert.deepEqual(g.edges, []);
});

test('a label with / or ~ gives a JSON pointer that still finds it (RFC 6901)', () => {
  const g = graph({ minimal: { structure: [{ label: 'a' }] }, 'x/y~z': { settings: [{ 'computation-label': [] }] } });
  assert.equal(g.nodes.find((n) => n.kind === 'settings').pointer, '/x~1y~0z/settings/0');
});

test('findings are counted on the innermost node that holds them, the rest on the dataset', () => {
  const g = graph(example('md-thermal-conductivity-cu'));
  const counts = badges(g.nodes, [
    { pointer: '/minimal/computation/1/input/0/role', severity: 'warning' },
    { pointer: '/minimal/computation/1', severity: 'error' },
    { pointer: '/minimal/computation/10', severity: 'error' },
    { pointer: '/ps/settings/0/algorithm/0', severity: 'info' },
    { pointer: '', severity: 'error' },
  ]);
  assert.deepEqual(counts.get('computation:gk-md'), { error: 1, warning: 1, info: 0 });
  assert.deepEqual(counts.get('settings:ps/0'), { error: 0, warning: 0, info: 1 });
  assert.deepEqual(counts.get('dataset'), { error: 2, warning: 0, info: 0 });
  assert.equal(counts.get('computation:eam-cu'), undefined);
});

test('the dataset is joined to each of its structures', () => {
  const g = graph({ minimal: { title: 'T', structure: [{ label: 's1' }, { label: 's2' }, {}] } });
  assert.deepEqual(g.edges.filter((e) => e.kind === 'dataset').map((e) => [e.source, e.target]),
    [['dataset', 'structure:s1'], ['dataset', 'structure:s2']]);
});
