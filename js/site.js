// Progressive enhancement: the full publication list remains visible without JavaScript.
const filterBar = document.querySelector('.filters');
const publications = [...document.querySelectorAll('.publication')];
const groups = [...document.querySelectorAll('.publication-group')];
const count = document.querySelector('.publication-count');

if (filterBar && count) {
  filterBar.hidden = false;
  filterBar.addEventListener('click', (event) => {
    const button = event.target.closest('button[data-filter]');
    if (!button) return;
    const selected = button.dataset.filter;
    for (const control of filterBar.querySelectorAll('button')) {
      control.setAttribute('aria-pressed', String(control === button));
    }
    for (const paper of publications) {
      paper.hidden = selected !== 'all' && paper.dataset.kind !== selected;
    }
    for (const group of groups) {
      group.hidden = ![...group.querySelectorAll('.publication')].some(paper => !paper.hidden);
    }
    const visible = publications.filter(paper => !paper.hidden).length;
    count.textContent = `Showing ${visible} of ${publications.length} works`;
  });
}
