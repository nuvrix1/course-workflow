// The two lists are personal bookmarks. Course progress lives in the players.
(() => {
  const tabs = [...document.querySelectorAll('[role="tab"]')];
  const list = document.getElementById('list');
  const table = list.querySelector('table');
  const rows = [...table.tBodies[0].rows];
  const storageKey = row => 'course-workflow.inactive.' + row.querySelector('a').getAttribute('href').replace(/index\.html$/, '');
  // A browser opened from disk may show a directory listing for a folder URL.
  if (location.protocol === 'file:') {
    for (const link of document.querySelectorAll('a[href$="/"]')) {
      if (link.protocol === 'file:') link.setAttribute('href', link.getAttribute('href') + 'index.html');
    }
  }
  const inactive = new Set();
  for (const row of rows) {
    try {
      if (localStorage.getItem(storageKey(row)) === '1') inactive.add(row);
    } catch { /* Keep the list in memory when storage is blocked. */ }
  }

  let showingInactive = history.state?.tab === 'inactive';
  function render() {
    const selected = showingInactive ? 'inactive' : 'active';
    for (const tab of tabs) {
      tab.setAttribute('aria-selected', tab.id === selected);
      tab.tabIndex = tab.id === selected ? 0 : -1;
    }
    list.setAttribute('aria-labelledby', selected);
    const action = showingInactive ? 'Make active' : 'Make inactive';
    for (const row of rows) {
      row.hidden = inactive.has(row) !== showingInactive;
      const button = row.querySelector('button');
      button.textContent = action;
      button.setAttribute('aria-label', action + ' · ' + row.querySelector('a').textContent);
    }
    table.hidden = rows.every(row => row.hidden);
    list.tabIndex = table.hidden ? 0 : -1;
    document.getElementById('empty-active').hidden = !table.hidden || showingInactive;
    document.getElementById('empty-inactive').hidden = !table.hidden || !showingInactive;
  }

  for (const tab of tabs) {
    tab.onclick = () => {
      showingInactive = tab.id === 'inactive';
      history.replaceState({tab: tab.id}, '');
      render();
    };
    tab.onkeydown = event => {
      let target;
      switch (event.key) {
        case 'Home': target = tabs[0]; break;
        case 'End': target = tabs[1]; break;
        case 'ArrowRight':
        case 'ArrowLeft': target = tabs.find(other => other !== tab); break;
        default: return;
      }
      event.preventDefault();
      target.focus();
      target.click();
    };
  }

  for (const row of rows) {
    row.querySelector('button').onclick = () => {
      if (inactive.has(row)) inactive.delete(row);
      else inactive.add(row);
      try {
        if (inactive.has(row)) localStorage.setItem(storageKey(row), '1');
        else localStorage.removeItem(storageKey(row));
      } catch {
        document.getElementById('storage-error').hidden = false;
      }
      render();
      document.querySelector('[aria-selected="true"]').focus();
    };
  }
  document.querySelector('[role="tablist"]').hidden = false;
  list.setAttribute('role', 'tabpanel');
  table.querySelectorAll('[hidden]').forEach(cell => { cell.hidden = false; });
  // Keep the selected tab when navigating between resources.
  window.addEventListener('hashchange', () => {
    history.replaceState({tab: showingInactive ? 'inactive' : 'active'}, '');
  });
  render();
})();
