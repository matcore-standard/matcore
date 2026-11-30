// Where a JSON pointer (RFC 6901) falls in a record's text, for marking findings in the editor (decision 0089 step 3).
import { parseTree } from 'jsonc-parser';

/**
 * Return {from, to}, the text offsets to mark for a pointer: a number, string, boolean or null whole; an object or
 * array at its key, or at its first character when it has none (a whole object would underline many lines). A pointer
 * to something absent, e.g. a missing required Property, marks the key of the nearest part that exists; text that is
 * not JSON is marked where the parser stopped (decision 0089, fourth amendment).
 *
 * @param {string} text the record as written.
 * @param {string} pointer a JSON pointer, '' for the whole record.
 * @param {boolean} [atKey] mark a property's key whatever its value, for a finding about the name itself.
 */
export function locate(text, pointer, atKey = false) {
  const errors = [];
  let node = parseTree(text, errors, { disallowComments: true });
  if (errors.length > 0) return { from: errors[0].offset, to: errors[0].offset + errors[0].length };
  let key;
  const keys = pointer === '' ? [] : pointer.slice(1).split('/').map((k) => k.replaceAll('~1', '/').replaceAll('~0', '~'));
  let found = 0;
  for (const k of keys) {
    if (node.type === 'object') {
      const property = node.children.find((p) => p.children[0].value === k);
      if (!property) break;
      [key, node] = property.children;
    } else if (node.type === 'array' && /^\d+$/.test(k) && Number(k) < node.children.length) {
      key = undefined;
      node = node.children[Number(k)];
    } else break;
    found += 1;
  }
  const container = node.type === 'object' || node.type === 'array';
  const span = found === keys.length && !container && !(atKey && key) ? node : key ?? (container ? { offset: node.offset, length: 1 } : node);
  return { from: span.offset, to: span.offset + span.length };
}
