// Bilder mit class="zoom" öffnen sich groß. Ohne JavaScript öffnet der Link einfach das Bild.
{
  const de = document.documentElement.lang === 'de', d = document.createElement('dialog');
  d.className = 'lupe';
  d.setAttribute('aria-label', de ? 'Bild vergrößert' : 'Enlarged image');
  d.innerHTML = `<img alt=""><button>${de ? 'Schließen' : 'Close'}</button>`;
  document.body.append(d);
  d.addEventListener('click', () => d.close());
  for (const a of document.querySelectorAll('.zoom')) a.addEventListener('click', e => {
    e.preventDefault();
    const i = d.firstChild;
    const b = a.querySelector('img');
    i.src = b.currentSrc || b.src;
    i.alt = b.alt;
    d.showModal();
  });
}
