// The site's copy of the viewer (decision 0089, third amendment): the package's page, validating in a Web Worker with
// the matcore wheel deployed beside it and Pyodide from jsDelivr at a pinned version.
import assert from 'node:assert/strict';
import { mkdtempSync, readdirSync, readFileSync, writeFileSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { join } from 'node:path';
import { test } from 'node:test';

import { assemble } from '../site.js';

const WHEEL = 'matcore-9.9.9-py3-none-any.whl';
const fakeWheel = () => {
  const dir = mkdtempSync(join(tmpdir(), 'wheel-'));
  writeFileSync(join(dir, WHEEL), 'wheel');
  return join(dir, WHEEL);
};

test('the site folder holds the page, its worker, the wheel the worker installs and the file naming it', () => {
  const out = join(mkdtempSync(join(tmpdir(), 'site-')), 'viewer');
  assemble(out, fakeWheel());
  assert.deepEqual(readdirSync(out).sort(),
    ['THIRD-PARTY-LICENSES.txt', 'index.html', 'site.json', WHEEL, 'style.css', 'viewer.js', 'worker.js'].sort());
  // viewer.js reads site.json beside itself, on the site's Viewer page as on index.html (fourth amendment).
  assert.deepEqual(JSON.parse(readFileSync(join(out, 'site.json'), 'utf8')), { wheel: WHEEL });
  assert.equal(readFileSync(join(out, WHEEL), 'utf8'), 'wheel');
});

test('the worker loads Pyodide from jsDelivr at a pinned version', () => {
  const worker = readFileSync(new URL('../src/worker.js', import.meta.url), 'utf8');
  assert.match(worker, /from 'https:\/\/cdn\.jsdelivr\.net\/pyodide\/v\d+\.\d+\.\d+\/full\/pyodide\.mjs'/);
});

test('only a matcore wheel is deployed', () => {
  const dir = mkdtempSync(join(tmpdir(), 'wheel-'));
  writeFileSync(join(dir, 'other-1.0-py3-none-any.whl'), '');
  assert.throws(() => assemble(join(dir, 'out'), join(dir, 'other-1.0-py3-none-any.whl')), /not a matcore wheel/);
});
