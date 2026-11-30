// Write the licence of every package whose code is in the bundle beside it: the runtime packages of package-lock.json,
// and the two that cytoscape-dagre inlines in its own dist file (installed as dev dependencies for their licences).
import { readdirSync, readFileSync, writeFileSync } from 'node:fs';

const INLINED = ['node_modules/@dagrejs/dagre', 'node_modules/@dagrejs/graphlib'];
const lock = JSON.parse(readFileSync('package-lock.json', 'utf8'));
const notices = Object.entries(lock.packages)
  .filter(([path, p]) => path !== '' && (!p.dev || INLINED.includes(path)))
  .map(([path, p]) => {
    const file = readdirSync(path).find((f) => /^licen[cs]e/i.test(f));
    if (!file) throw new Error(`${path} has no licence file`);
    const name = path.replace(/^.*node_modules\//, '');
    const via = INLINED.includes(path) ? ', inlined by cytoscape-dagre' : '';
    return `${name} ${p.version} (${p.license}${via})\n\n${readFileSync(`${path}/${file}`, 'utf8').trim()}\n`;
  });
writeFileSync('../src/matcore/viewer/static/THIRD-PARTY-LICENSES.txt',
  `The MatCore viewer's viewer.js bundles these packages.\n\n${notices.join(`\n${'-'.repeat(79)}\n\n`)}`);
