// Sixth cut: everything the bridge scenes need, in order (a request's list of scripts is limited to 80 characters).
// bridge5 stays: the scene after the bridge (a_scale5.js) uses it. bridge6 is the bridge with the fourth cut's fraying.
document.write(['people', 'bloom', 'objects', 'cradle', 'phone', 'orchid', 'cut4', 'a_look4', 'rise4', 'phone4', 'rest', 'wonder', 'a_look5', 'wonder5', 'bridge5', 'bridge6'].map(f => `<script src="${f.startsWith('a_') ? f : 'f_' + f}.js"><\/script>`).join(''));
