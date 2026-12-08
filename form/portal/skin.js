/* Fight Form skin: kit masthead + a card strip from form/data/index.json (real data). */
(function () {
  const wrap = document.querySelector('.wrap'), oldMast = document.querySelector('.wrap>.mast');
  if (!wrap || !window.PK) return;
  PK.mount(oldMast || wrap.firstElementChild, PK.mast({
    word: 'Fight Form', em: '', href: '#/', tagline: 'Past performances · line history · projections, every UFC fight',
    icon: window.pkIcon ? pkIcon('glove', 'x2') : '',
    util: [['Fight Form', '#/'], ['Cards', '#/cards'], ['Fighters', '#/fighters'], ['Model', '#/model']],
  }), 'before');
  fetch('form/data/index.json', { cache: 'no-store' }).then(r => r.json()).then(d => {
    const evs = [...(d.upcoming || []), ...(d.events || [])].slice(0, 10);
    if (!evs.length) return;
    const items = evs.map(e => {
      const [a, b] = String(e.main || e.name).split(/\s+vs\.?\s+/i).map(s => s.trim().split(' ').slice(-1)[0]);
      const dt = new Date(e.date + 'T12:00:00Z').toLocaleDateString('en-US', { weekday: 'short', month: 'short', day: 'numeric', timeZone: 'UTC' });
      return { st: dt, href: '#/card/' + e.slug, lines: [[a || '', 'vs'], [b || '', (e.nf || '?') + ' bouts']] };
    });
    PK.mount(document.querySelector('.pk-mast'), PK.strip('UFC cards', items), 'after');
  }).catch(() => {});
  const keep = () => { const a = document.querySelector('.wrap>.nav a.on'); if (a) a.scrollIntoView({ inline: 'center', block: 'nearest' }); };
  window.addEventListener('hashchange', () => setTimeout(keep, 200)); window.addEventListener('load', () => setTimeout(keep, 400));
})();
