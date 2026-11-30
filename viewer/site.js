// Assemble the site's copy of the viewer (decision 0089, third amendment): node site.js OUT WHEEL writes the package's
// page, the Web Worker and the wheel into OUT, the page marked with the wheel's name so that it validates in the
// browser. The package release workflow deploys OUT as the site's viewer/.
import { copyFileSync, mkdirSync, readFileSync, writeFileSync } from 'node:fs';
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
  for (const file of ['style.css', 'viewer.js', 'THIRD-PARTY-LICENSES.txt']) copyFileSync(new URL(file, STATIC), `${out}/${file}`);
  copyFileSync(new URL('src/worker.js', import.meta.url), `${out}/worker.js`);
  copyFileSync(wheel, `${out}/${name}`);
  const page = readFileSync(new URL('index.html', STATIC), 'utf8');
  if (!page.includes('<html lang="en">')) throw new Error('index.html has no <html lang="en"> to mark');
  writeFileSync(`${out}/index.html`, page.replace('<html lang="en">', `<html lang="en" data-wheel="${name}">`));
}

if (import.meta.url === pathToFileURL(process.argv[1]).href) assemble(process.argv[2], process.argv[3]);
