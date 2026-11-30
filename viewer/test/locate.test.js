// Where a finding's JSON pointer falls in the record's text, so the editor can mark it and the graph can jump to it.
import assert from 'node:assert/strict';
import { test } from 'node:test';

import { locate } from '../src/locate.js';

const at = (text, pointer, key) => {
  const { from, to } = locate(text, pointer, key);
  return text.slice(from, to);
};

test('a number, string, boolean or null is marked at itself, an object or array at its key', () => {
  const text = '{"a": {"b": 1}, "c": [10, {"d": true}], "e": null}';
  assert.equal(at(text, '/a/b'), '1');
  assert.equal(at(text, '/a'), '"a"');
  assert.equal(at(text, '/c/0'), '10');
  assert.equal(at(text, '/c/1'), '{');
  assert.equal(at(text, '/c/1/d'), 'true');
  assert.equal(at(text, '/e'), 'null');
});

test('the whole record is marked at its first character', () => {
  assert.deepEqual(locate('  {"a": 1}', ''), { from: 2, to: 3 });
});

test('a pointer to something absent, e.g. a missing required Property, marks the nearest part that exists', () => {
  const text = '{"a": {"b": 1}, "c": [10]}';
  assert.equal(at(text, '/a/missing'), '"a"');
  assert.equal(at(text, '/c/5'), '"c"');
  assert.equal(at(text, '/a/b/deeper'), '"b"');
});

test('a key with / or ~ is found from its escaped pointer, and a digit names a key in an object (RFC 6901)', () => {
  const text = '{"x/y~z": 1, "0": 2}';
  assert.equal(at(text, '/x~1y~0z'), '1');
  assert.equal(at(text, '/0'), '2');
});

test('text that is not JSON is marked where the parser stopped', () => {
  assert.equal(locate('{"a": }', '').from, 6);
  assert.equal(locate('{"a": 1,}', '/a').from, 8);
  assert.equal(locate('', '').from, 0);
});

test('a finding about a name itself, e.g. an unexpected one, is marked at its key', () => {
  const text = '{"a": {"tsk": "Dynamics"}, "b": [1]}';
  assert.equal(at(text, '/a/tsk', true), '"tsk"');
  assert.equal(at(text, '/b/0', true), '1');
});
