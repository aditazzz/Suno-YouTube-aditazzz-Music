// Fifth cut (Dec 1, 2026): the bridge and the scale scene, rebuilt from the bridge look frames Adita approved on Nov 30
// (a_look5.js, round 3). The render watcher takes at most 80 characters of script names, so this file loads everything the
// two scenes need, in order; a request names only "dep5" and the scene: dep5,a_weave5 or dep5,a_scale5.
document.write(['people', 'bloom', 'objects', 'cradle', 'phone', 'orchid', 'cut4', 'a_look4', 'rise4', 'phone4', 'rest', 'wonder', 'a_look5', 'wonder5', 'bridge5'].map(f => `<script src="${f.startsWith('a_') ? f : 'f_' + f}.js"><\/script>`).join(''));
