// Where a JSON pointer (RFC 6901) falls in a record's text, for marking findings in the editor (decision 0089 step 3).
import { parseTree } from 'jsonc-parser';

/**
 * Return {from, to}, the text offsets to mark for a pointer: a property's key, an array entry or the record at its
 * first character (a whole object would underline many lines), a scalar entry whole. A pointer to something absent
 * marks the nearest part that exists; text that is not JSON is marked where the parser stopped.
 *
 * @param {string} text the record as written.
 * @param {string} pointer a JSON pointer, '' for the whole record.
 */
export function locate(text, pointer) {
  const errors = [];
  let node = parseTree(text, errors, { disallowComments: true });
  if (errors.length > 0) return { from: errors[0].offset, to: errors[0].offset + errors[0].length };
  let key;
  const keys = pointer === '' ? [] : pointer.slice(1).split('/').map((k) => k.replaceAll('~1', '/').replaceAll('~0', '~'));
  for (const k of keys) {
    if (node.type === 'object') {
      const property = node.children.find((p) => p.children[0].value === k);
      if (!property) break;
      [key, node] = property.children;
    } else if (node.type === 'array' && /^\d+$/.test(k) && Number(k) < node.children.length) {
      key = undefined;
      node = node.children[Number(k)];
    } else break;
  }
  const span = key ?? (node.type === 'object' || node.type === 'array' ? { offset: node.offset, length: 1 } : node);
  return { from: span.offset, to: span.offset + span.length };
}
