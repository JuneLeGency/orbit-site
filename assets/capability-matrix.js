(() => {
  const search = document.querySelector('#q');
  const channel = document.querySelector('#channel');
  const counter = document.querySelector('#count');
  function update() {
    let count = 0;
    const query = search.value.trim().toLowerCase();
    document.querySelectorAll('.matrix').forEach(section => {
      const route = channel.value;
      let shown = 0;
      section.querySelectorAll('[data-col]').forEach(cell => {
        cell.hidden = Boolean(route && cell.dataset.col !== route);
      });
      section.querySelectorAll('tbody tr').forEach(row => {
        const state = route && row.querySelector('[data-col="' + route + '"]')?.dataset.state;
        row.hidden = Boolean((route && state !== 'Y' && state !== 'P') ||
          (query && !row.querySelector('th').textContent.toLowerCase().includes(query)));
        if (!row.hidden) shown++;
      });
      section.hidden = !shown;
      count += shown;
    });
    counter.textContent = count + (count === 1 && counter.dataset.one || counter.dataset.unit);
    document.querySelector('#empty').hidden = Boolean(count);
  }
  search.addEventListener('input', update);
  channel.addEventListener('change', update);
  document.querySelector('#reset').addEventListener('click', () => {
    search.value = ''; channel.value = ''; update(); search.focus();
  });
  document.querySelector('.tools').hidden = false;
  update();
})();
