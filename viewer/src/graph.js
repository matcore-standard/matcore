// A record's main parts and their links, for the viewer's left panel (decision 0089 step 3). Pure functions: no
// drawing, no editor; a record being edited may be any JSON value, and whatever does not fit is left out.

const list = (value) => (Array.isArray(value) ? value : []);
const object = (value) => (value !== null && typeof value === 'object' && !Array.isArray(value) ? value : {});
const text = (value) => (typeof value === 'string' && value !== '' ? value : undefined);
const pointer = (...path) => path.map((p) => `/${String(p).replaceAll('~', '~0').replaceAll('/', '~1')}`).join('');

/**
 * Return the nodes and edges of a record.
 *
 * Nodes {id, kind, label, detail?, pointer}: the dataset; each labelled structure and computation of minimal; each
 * settings block of a method section; each outside dataset an input names. Edges {source, target, kind, label?}: the
 * dataset to each of its structures, an input from its source (role as label), a structure to the computations naming
 * it, a settings block to the computations it describes. A reference to nothing in the record gives no edge.
 *
 * @param {*} record the parsed JSON of a record.
 */
export function graph(record) {
  const sections = object(record);
  const minimal = object(sections.minimal);
  const nodes = [{ id: 'dataset', kind: 'dataset', label: text(minimal.title) ?? 'Dataset', pointer: '/minimal' }];
  const edges = [];
  const has = (id) => nodes.some((n) => n.id === id);

  list(minimal.structure).forEach((s, i) => {
    const label = text(object(s).label);
    if (!label || has(`structure:${label}`)) return;
    nodes.push({ id: `structure:${label}`, kind: 'structure', label, pointer: pointer('minimal', 'structure', i) });
    edges.push({ source: 'dataset', target: `structure:${label}`, kind: 'dataset' });
  });
  const computations = list(minimal.computation).map(object);
  computations.forEach((c, i) => {
    const label = text(c.label);
    if (!label || has(`computation:${label}`)) return;
    const detail = [text(c.method), text(c.task)].filter(Boolean).join(' · ');
    nodes.push({ id: `computation:${label}`, kind: 'computation', label, detail,
      pointer: pointer('minimal', 'computation', i) });
  });

  computations.forEach((c, i) => {
    const target = `computation:${text(c.label)}`;
    if (!text(c.label)) return;
    for (const s of list(c['structure-label'])) {
      if (has(`structure:${s}`)) edges.push({ source: `structure:${s}`, target, kind: 'structure' });
    }
    list(c.input).map(object).forEach((input, j) => {
      const dataset = text(input.dataset);
      const name = text(input['computation-label']);
      const source = dataset ? `external:${dataset}` : name && `computation:${name}`;
      if (dataset && !has(source)) {
        nodes.push({ id: source, kind: 'external', label: dataset, pointer: pointer('minimal', 'computation', i, 'input', j) });
      }
      if (!has(source)) return;
      const role = text(input.role) ?? '';
      edges.push({ source, target, kind: 'input', label: dataset && name ? `${role} (${name})` : role });
    });
  });

  for (const [section, content] of Object.entries(sections)) {
    if (section === 'minimal') continue;
    list(object(content).settings).forEach((block, i) => {
      const id = `settings:${section}/${i}`;
      nodes.push({ id, kind: 'settings', label: section, pointer: pointer(section, 'settings', i) });
      for (const c of list(object(block)['computation-label'])) {
        if (has(`computation:${c}`)) edges.push({ source: id, target: `computation:${c}`, kind: 'settings' });
      }
    });
  }
  return { nodes, edges };
}

/**
 * Return the findings counted per node: Map of node id to {error, warning, info}. A finding belongs to the node whose
 * pointer is the longest prefix of its own; one under no other node belongs to the dataset.
 *
 * @param {Array<{id: string, pointer: string}>} nodes the graph's nodes.
 * @param {Array<{pointer: string, severity: string}>} findings the validator's findings.
 */
export function badges(nodes, findings) {
  const counts = new Map();
  for (const f of findings) {
    const owner = nodes
      .filter((n) => n.kind !== 'dataset' && (f.pointer === n.pointer || f.pointer.startsWith(`${n.pointer}/`)))
      .reduce((best, n) => (best && best.pointer.length >= n.pointer.length ? best : n), undefined);
    const id = owner?.id ?? 'dataset';
    const count = counts.get(id) ?? { error: 0, warning: 0, info: 0 };
    if (f.severity in count) count[f.severity] += 1;
    counts.set(id, count);
  }
  return counts;
}
