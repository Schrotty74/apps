// Hell und dunkel. Ohne eigene Wahl gilt die Einstellung am Gerät.
// Alles mit data-nur="dunkel" oder data-nur="hell" gilt nur in diesem Modus.
const nacht = matchMedia('(prefers-color-scheme:dark)'), wurzel = document.documentElement;
function modus() {
  let w; try { w = localStorage.modus; } catch {}
  const d = w ? w === 'dunkel' : nacht.matches;
  wurzel.dataset.modus = d ? 'dunkel' : 'hell';
  // „only light“ verhindert, dass Safari (Adaptive Dark Mode) eine hell gestellte Seite selbst abdunkelt
  const schema = d ? 'dark' : 'only light';
  wurzel.style.colorScheme = schema;
  document.querySelector('meta[name=color-scheme]')?.setAttribute('content', schema);
  document.querySelectorAll('[data-nur]').forEach(e => e.media = (e.dataset.nur === 'dunkel') === d ? 'all' : 'not all');
}
function modusWechsel() {
  const d = wurzel.dataset.modus !== 'dunkel';
  // Entspricht die Wahl dem Gerät, folgt die Seite wieder automatisch dem Gerät
  try { d === nacht.matches ? localStorage.removeItem('modus') : localStorage.modus = d ? 'dunkel' : 'hell'; } catch {}
  modus();
}
modus();
nacht.addEventListener('change', modus);
addEventListener('DOMContentLoaded', modus);
addEventListener('pageshow', modus);
