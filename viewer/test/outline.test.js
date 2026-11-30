// How the editor presents a record's text: which blocks start folded, and which keys are the standard's.
import assert from 'node:assert/strict';
import { test } from 'node:test';

import { keys, sectionFolds } from '../src/outline.js';

test('each section of the record starts folded, so the reader first sees only the sections', () => {
  const text = '{"minimal": {"a": 1}, "dft": {"settings": [1]}, "x-n": 3, "e": {}}';
  // CodeMirror's JSON folding hides what lies between the braces.
  assert.deepEqual(sectionFolds(text).map(({ from, to }) => text.slice(from, to)),
    ['"a": 1', '"settings": [1]']);
  assert.deepEqual(sectionFolds('[1, 2]'), []);
  assert.deepEqual(sectionFolds('{"a": '), []);
});

test('a key is the standard\'s unless it is an x- member, inside one, or reported as unexpected', () => {
  const text = '{"minimal": {"title": "T", "tsk": {"deep": 1}, "x-n": {"k": 2}}}';
  const findings = [{ pointer: '/minimal/tsk', rule: 'JSON Schema: additionalProperties' },
    { pointer: '/minimal/title', rule: 'JSON Schema: type' }];
  assert.deepEqual(keys(text, findings).map(({ from, to, standard }) => [text.slice(from, to), standard]), [
    ['"minimal"', true], ['"title"', true], ['"tsk"', false], ['"deep"', false], ['"x-n"', false], ['"k"', false]]);
  assert.deepEqual(keys('{"a": ', []), []);
});
