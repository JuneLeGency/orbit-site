(function () {
  'use strict';
  const en = document.documentElement.lang === 'en';
  const cards = [...document.querySelectorAll('.result-card')];
  const extra = [...document.querySelectorAll('.extra-record')];
  const search = document.getElementById('app-search');
  const status = document.getElementById('app-status');
  const expand = document.getElementById('catalog-expand');
  const count = document.getElementById('catalog-count');
  const layout = document.getElementById('tablet-layout');
  const fit = document.getElementById('large-screen');
  const columns = document.querySelector('.matrix-columns');
  const pageSize = 12;
  let limit = pageSize;

  function render() {
    const query = search.value.trim().toLocaleLowerCase();
    const matching = cards.filter(card =>
      card.dataset.keywords.toLocaleLowerCase().includes(query) &&
      (!fit.value || card.dataset.largeScreen === fit.value) &&
      (!layout.value || card.dataset.layout === layout.value ||
        (layout.value === 'normal' && card.dataset.normal === '1')) &&
      (!status.value || (status.value === 'ranked' && card.dataset.ranked === '1') ||
        card.dataset.bucket === status.value ||
        card.dataset.conditions.split(' ').includes(status.value)));
    const visible = new Set(matching.slice(0, limit));
    cards.forEach(card => { card.hidden = !visible.has(card); });
    const extras = extra.filter(row =>
      !fit.value && !layout.value && (!status.value || status.value === 'supplemental') &&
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
    columns.hidden = !visible.size;
    expand.hidden = visible.size === matching.length;
    return matching;
  }

  for (const control of [search, status, layout, fit]) {
    control.addEventListener('input', () => {
      limit = pageSize;
      render();
    });
  }

  expand.addEventListener('click', () => {
    const previousLimit = limit;
    limit += pageSize;
    render()[previousLimit]?.focus();
  });

  const chartRows = [...document.querySelectorAll('.chart-table tbody tr')];
  const filters = [...document.querySelectorAll('[data-chart-filter]')];
  const searchChart = document.getElementById('chart-search');
  const moreRanks = document.getElementById('chart-expand');
  const chartCount = document.getElementById('chart-count');
  let group = 'all';
  let chartLimit = 10;

  function renderChart() {
    const query = searchChart.value.trim().toLocaleLowerCase();
    const matches = chartRows.filter(row =>
      (group === 'all' || row.dataset.group === group || row.dataset.result === group) &&
      row.dataset.search.toLocaleLowerCase().includes(query));
    const visible = new Set(matches.slice(0, chartLimit));
    chartRows.forEach(row => { row.hidden = !visible.has(row); });
    filters.forEach(button => {
      button.setAttribute('aria-pressed', String(button.dataset.chartFilter === group));
    });
    moreRanks.hidden = visible.size === matches.length;
    chartCount.textContent = matches.length
      ? (en ? `Showing ${visible.size} of ${matches.length}` : `显示 ${visible.size} / ${matches.length} 款`)
      : (en ? 'No matching apps' : '没有匹配的应用');
    return matches;
  }

  filters.forEach(button => button.addEventListener('click', () => {
    group = button.dataset.chartFilter;
    chartLimit = 10;
    renderChart();
  }));
  searchChart.addEventListener('input', () => {
    chartLimit = 10;
    renderChart();
  });
  moreRanks.addEventListener('click', () => {
    const next = chartLimit;
    chartLimit += 20;
    const row = renderChart()[next];
    if (row) {
      row.tabIndex = -1;
      row.focus({preventScroll: true});
    }
  });
  renderChart();

  const topics = [...document.querySelectorAll('.issue-filters [data-topic]')];
  const sections = [...document.querySelectorAll('.issue-section')];
  const limitPreview = 5;

  function filterIssues(topic) {
    for (const link of topics) {
      if (link.dataset.topic === topic) link.setAttribute('aria-current', 'true');
      else link.removeAttribute('aria-current');
    }
    let onlyPassed = true;
    for (const section of sections) {
      const expandIssues = section.querySelector('[data-issue-expand]');
      const limited = section.id === 'issues-stable';
      let total = 0;
      for (const row of section.querySelectorAll('li[data-topics]')) {
        const matches = topic === 'all' || row.dataset.topics.split(' ').includes(topic);
        if (matches) total++;
        row.hidden = !matches || (expandIssues && topic === 'all' && total > limitPreview);
        for (const label of row.querySelectorAll('[data-limit]')) {
          label.hidden = topic !== 'all' && label.dataset.limit !== topic;
        }
      }
      section.hidden = total === 0;
      if (total && !limited) onlyPassed = false;
      section.querySelector('h3 b').textContent = total;
      if (expandIssues) expandIssues.hidden = topic !== 'all' || total <= limitPreview;
    }
    document.getElementById('issue-no-failures').hidden = !onlyPassed || topic === 'all';
  }

  sections.forEach(section => {
    const button = section.querySelector('[data-issue-expand]');
    button?.addEventListener('click', () => {
      const rest = [...section.querySelectorAll('li[hidden]')];
      rest.forEach(row => { row.hidden = false; });
      button.hidden = true;
      rest[0]?.querySelector('a').focus();
    });
  });

  function revealHash() {
    let id;
    try { id = decodeURIComponent(location.hash.slice(1)); } catch { return; }
    const target = document.getElementById(id);
    if (target?.matches('.issue-filters [data-topic]')) {
      filterIssues(target.dataset.topic);
      document.querySelector('.issue-filters').scrollIntoView({block: 'start'});
      return;
    }
    if (!id || id === 'startup-retest' || target?.matches('.issue-section')) filterIssues('all');
    if (target?.matches('.issue-section')) {
      target.querySelectorAll('li[hidden]').forEach(row => { row.hidden = false; });
      const button = target.querySelector('[data-issue-expand]');
      if (button) button.hidden = true;
      target.scrollIntoView({block: 'start'});
    }
    if (target?.matches('details')) target.open = true;
    if (!target?.matches('.result-card, .extra-record')) return;
    search.value = '';
    status.value = '';
    layout.value = '';
    fit.value = '';
    limit = Math.max(limit, cards.indexOf(target) + 1);
    render();
    requestAnimationFrame(() => {
      (target.querySelector('summary') || target).focus({preventScroll: true});
      target.scrollIntoView({block: 'center'});
    });
  }

  render();
  filterIssues('all');
  revealHash();
  window.addEventListener('hashchange', revealHash);
})();
