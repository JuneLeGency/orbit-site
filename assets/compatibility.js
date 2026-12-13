(function () {
  'use strict';
  const en = document.documentElement.lang === 'en';
  const cards = [...document.querySelectorAll('.result-card')];
  const extra = [...document.querySelectorAll('.extra-record')];
  const search = document.getElementById('app-search');
  const status = document.getElementById('app-status');
  const expand = document.getElementById('catalog-expand');
  const count = document.getElementById('catalog-count');
  let limit = 36;

  function render() {
    const query = search.value.trim().toLocaleLowerCase();
    const matching = cards.filter(card =>
      card.dataset.keywords.toLocaleLowerCase().includes(query) &&
      (!status.value || card.dataset.bucket === status.value ||
        card.dataset.conditions.split(' ').includes(status.value)));
    const visible = new Set(matching.slice(0, limit));
    cards.forEach(card => { card.hidden = !visible.has(card); });
    const extras = extra.filter(row =>
      (!status.value || status.value === 'supplemental') &&
      row.dataset.keywords.toLocaleLowerCase().includes(query));
    extra.forEach(row => {
      row.hidden = !extras.includes(row);
      if (!row.hidden && (query || status.value)) row.open = true;
    });
    const summary = [];
    if (matching.length) {
      summary.push(en ? `Showing ${visible.size} of ${matching.length} in the matrix` : `三机矩阵显示 ${visible.size} / ${matching.length} 款`);
    }
    if (extras.length) {
      summary.push(en ? `${extras.length} separate record${extras.length === 1 ? '' : 's'}` : `专项记录 ${extras.length} 款`);
    }
    count.textContent = summary.join(' · ') || (en ? 'No matching apps' : '没有匹配的应用');
    expand.hidden = visible.size === matching.length;
    return matching;
  }

  for (const control of [search, status]) {
    control.addEventListener('input', () => {
      limit = 36;
      render();
    });
  }

  expand.addEventListener('click', () => {
    const previousLimit = limit;
    limit += 36;
    render()[previousLimit]?.focus();
  });

  function revealHash() {
    let id;
    try { id = decodeURIComponent(location.hash.slice(1)); } catch { return; }
    const target = document.getElementById(id);
    if (target?.matches('details')) target.open = true;
    if (!target?.matches('.result-card, .extra-record')) return;
    search.value = '';
    status.value = '';
    limit = Math.max(limit, cards.indexOf(target) + 1);
    render();
    requestAnimationFrame(() => {
      (target.querySelector('summary') || target).focus({preventScroll: true});
      target.scrollIntoView({block: 'center'});
    });
  }

  render();
  revealHash();
  window.addEventListener('hashchange', revealHash);
})();
