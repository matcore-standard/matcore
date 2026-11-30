// Assemble the site's copy of the viewer (decision 0089, third and fourth amendments): node site.js OUT WHEEL writes the
// package's page and script, the Web Worker, the wheel and site.json naming it into OUT; viewer.js finds site.json beside
// itself and validates in the browser. The package release workflow deploys OUT as the site's viewer/, which the
// site's Viewer page (docs/viewer.md) loads.
import { copyFileSync, mkdirSync, writeFileSync } from 'node:fs';
import { basename } from 'node:path';
import { pathToFileURL } from 'node:url';

const STATIC = new URL('../src/matcore/viewer/static/', import.meta.url);

/**
 * Write the site's viewer into a folder.
 *
 * @param {string} out the folder, created if absent.
 * @param {string} wheel the path of the matcore wheel to deploy.
 */
export function assemble(out, wheel) {
  const name = basename(wheel);
  if (!/^matcore-[^-]+-py3-none-any\.whl$/.test(name)) throw new Error(`${name} is not a matcore wheel`);
  mkdirSync(out, { recursive: true });
  for (const file of ['index.html', 'style.css', 'viewer.js', 'THIRD-PARTY-LICENSES.txt']) copyFileSync(new URL(file, STATIC), `${out}/${file}`);
  copyFileSync(new URL('src/worker.js', import.meta.url), `${out}/worker.js`);
  copyFileSync(wheel, `${out}/${name}`);
  writeFileSync(`${out}/site.json`, JSON.stringify({ wheel: name }));
}

if (import.meta.url === pathToFileURL(process.argv[1]).href) assemble(process.argv[2], process.argv[3]);
