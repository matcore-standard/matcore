// How the editor presents a record's text (decision 0089, fourth amendment): the blocks that start folded and which
// keys are the standard's. Pure functions of the text, like locate.js.
import { parseTree } from 'jsonc-parser';

const tree = (text) => {
  const errors = [];
  const root = parseTree(text, errors, { disallowComments: true });
  return errors.length ? undefined : root;
};

/**
 * Return the ranges to fold so that only the record's sections show: the inside of each top-level object or array
 * value, as CodeMirror's JSON folding gives it. None when the text is not a JSON object.
 *
 * @param {string} text the record's text.
 */
export function sectionFolds(text) {
  const root = tree(text);
  if (root?.type !== 'object') return [];
  return root.children.map((p) => p.children[1])
    .filter((v) => (v.type === 'object' || v.type === 'array') && v.children.length)
    .map((v) => ({ from: v.offset + 1, to: v.offset + v.length - 1 }));
}

/**
 * Return every key of the record with whether the standard defines it there: {from, to, standard}. A key is the
 * record's own when it begins with x-, lies inside such a member, or the validator reports it as unexpected (or lies
 * inside one so reported). None when the text is not JSON.
 *
 * @param {string} text the record's text.
 * @param {Array<{pointer: string, rule: string}>} findings the validator's findings.
 */
export function keys(text, findings) {
  const unexpected = new Set(findings.filter((f) => f.rule === 'JSON Schema: additionalProperties').map((f) => f.pointer));
  const out = [];
  const walk = (node, path, own) => {
    if (node.type === 'array') node.children.forEach((c, i) => walk(c, `${path}/${i}`, own));
    if (node.type !== 'object') return;
    for (const [key, value] of node.children.map((p) => p.children)) {
      const at = `${path}/${String(key.value).replaceAll('~', '~0').replaceAll('/', '~1')}`;
      const mine = own || key.value.startsWith('x-') || unexpected.has(at);
      out.push({ from: key.offset, to: key.offset + key.length, standard: !mine });
      walk(value, at, mine);
    }
  };
  const root = tree(text);
  if (root) walk(root, '', false);
  return out;
}
