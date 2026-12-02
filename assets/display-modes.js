(() => {
  const group = document.querySelector('#view-picks');
  const gallery = document.querySelector('.steps');
  const buttons = [...group.querySelectorAll('button')];
  function select(button) {
    for (const item of buttons) {
      const active = item === button;
      item.setAttribute('aria-pressed', String(active));
      document.getElementById(item.dataset.target).hidden = !active;
    }
  }
  buttons.forEach(button => {
    button.setAttribute('aria-controls', button.dataset.target);
    button.addEventListener('click', () => select(button));
  });
  group.hidden = false;
  gallery.classList.add('interactive');
  select(buttons[0]);
})();
