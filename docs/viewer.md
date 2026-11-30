# Viewer

<!-- The viewer is deployed with each package release in the unversioned viewer/ folder at the site's root, which
this page loads (decision 0089, fourth amendment). A local build of the site has no such folder. -->
<link rel="stylesheet" href="../../viewer/style.css">
<div id="mc-viewer"></div>
<script type="module" src="../../viewer/viewer.js" onerror="document.getElementById('mc-viewer').outerHTML = '<p>The viewer could not be loaded. It is deployed with each release of the matcore package and is not part of a local build of this site. On your own machine, run <code>matcore view</code>.</p>'"></script>
