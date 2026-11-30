// The site viewer's validator (decision 0089, third amendment): Pyodide from jsDelivr at a pinned version, the matcore
// wheel named in this script's ?wheel= installed from beside the page. Answers {id, name, arg} with {id, result} or
// {id, error}, the calls of matcore.viewer.calls. Not bundled: the site copies it as it is (site.js).
import { loadPyodide } from 'https://cdn.jsdelivr.net/pyodide/v314.0.8/full/pyodide.mjs';

const ready = (async () => {
  const pyodide = await loadPyodide();
  await pyodide.loadPackage('micropip');
  const micropip = pyodide.pyimport('micropip');
  await micropip.install(new URL(new URL(self.location).searchParams.get('wheel'), self.location).href);
  // micropip takes jsonschema from Pyodide's own packages and drops matcore's [format-nongpl] extra, without which
  // formats such as uri pass unchecked. Install the extra's packages from jsonschema's metadata, before anything
  // imports jsonschema, which registers its format checkers on import.
  await micropip.install(pyodide.runPython(`import importlib.metadata
[r.split(';')[0].strip() for r in importlib.metadata.requires('jsonschema') if "extra == 'format-nongpl'" in r]`));
  return pyodide.runPython('import json\nfrom matcore.viewer.calls import call\nlambda name, arg: json.dumps(call(name, arg))');
})();

self.onmessage = async ({ data: { id, name, arg } }) => {
  try {
    self.postMessage({ id, result: JSON.parse((await ready)(name, arg)) });
  } catch (e) {
    self.postMessage({ id, error: String(e?.message ?? e) });
  }
};
