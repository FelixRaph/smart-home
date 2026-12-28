document.querySelectorAll('.nav-button').forEach((button) => {
  button.addEventListener('click', () => {
    const target = button.dataset.target;
    document.querySelectorAll('.nav-button').forEach((item) => {
      const active = item === button;
      item.classList.toggle('active', active);
      item.setAttribute('aria-selected', String(active));
    });
    document.querySelectorAll('.tab-panel').forEach((panel) => {
      const active = panel.dataset.tab === target;
      panel.hidden = !active;
      panel.classList.toggle('active', active);
    });
  });
});
