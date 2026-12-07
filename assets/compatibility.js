(function () {
  'use strict';
  const en = document.documentElement.lang === 'en';
  const cards = [...document.querySelectorAll('.result-card')];
  const search = document.getElementById('app-search');
  const status = document.getElementById('app-status');
  const expand = document.getElementById('catalog-expand');
  const count = document.getElementById('catalog-count');
  let limit = 36;

  function render() {
    const query = search.value.trim().toLocaleLowerCase();
    const matching = cards.filter(card =>
      card.dataset.keywords.toLocaleLowerCase().includes(query) &&
      (!status.value || card.dataset.bucket === status.value));
    const visible = new Set(matching.slice(0, limit));
    cards.forEach(card => { card.hidden = !visible.has(card); });
    count.textContent = en ? `Showing ${visible.size} of ${matching.length}` : `显示 ${visible.size} / ${matching.length} 款`;
    expand.hidden = visible.size === matching.length;
  }

  for (const control of [search, status]) {
    control.addEventListener('input', () => {
      limit = 36;
      render();
    });
  }

  expand.addEventListener('click', () => {
    limit += 36;
    render();
  });

  function revealHash() {
    let id;
    try { id = decodeURIComponent(location.hash.slice(1)); } catch { return; }
    if (id === 'startup-retest') {
      document.querySelector('.repair-list').open = true;
      return;
    }
    const target = document.getElementById(id);
    if (!target || !target.classList.contains('result-card')) return;
    search.value = '';
    status.value = '';
    limit = Math.max(limit, cards.indexOf(target) + 1);
    render();
    requestAnimationFrame(() => target.scrollIntoView({block: 'center'}));
  }

  render();
  revealHash();
  window.addEventListener('hashchange', revealHash);
})();
