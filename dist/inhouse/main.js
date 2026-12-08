const tabs = [...document.querySelectorAll('[data-tab]')];
function selectTab(active) {
  for (const tab of tabs) {
    const selected = tab === active;
    tab.setAttribute('aria-selected', String(selected));
    tab.tabIndex = selected ? 0 : -1;
    document.getElementById(tab.getAttribute('aria-controls')).hidden = !selected;
  }
}
tabs.forEach((tab, index) => {
  tab.addEventListener('click', () => selectTab(tab));
  tab.addEventListener('keydown', event => {
    const targets = {
      Home: 0,
      End: tabs.length - 1,
      ArrowLeft: (index + tabs.length - 1) % tabs.length,
      ArrowRight: (index + 1) % tabs.length
    };
    const next = tabs[targets[event.key]];
    if (!next) return;
    event.preventDefault();
    selectTab(next);
    next.focus();
  });
});

const menu = document.getElementById('menubutton');
const nav = document.getElementById('mainnav');
function setMenu(open) {
  menu.setAttribute('aria-expanded', String(open));
  nav.classList.toggle('is-open', open);
  menu.textContent = open ? '閉じる −' : 'MENU ＋';
}
menu.addEventListener('click', () => setMenu(!nav.classList.contains('is-open')));
document.addEventListener('click', event => {
  if (!menu.contains(event.target)) setMenu(false);
});
document.addEventListener('keydown', event => {
  if (event.key === 'Escape' && nav.classList.contains('is-open')) {
    setMenu(false);
    menu.focus();
  }
});

const privacy = document.getElementById('privacy');
document.querySelector('a[href="#privacy"]').addEventListener('click', () => {
  privacy.open = true;
});
if (location.hash === '#privacy') privacy.open = true;
