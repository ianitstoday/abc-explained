(() => {
  const table = document.getElementById('statement-table');
  const search = document.getElementById('statement-search');
  const area = document.getElementById('area-filter');
  const count = document.getElementById('visible-count');
  const empty = document.getElementById('empty-results');
  if (!table || !search || !area || !count) return;

  const rows = Array.from(table.querySelectorAll('tbody tr[data-statement]'));
  count.setAttribute('aria-live', 'polite');

  function filter() {
    const query = search.value.trim().toLowerCase();
    let visible = 0;
    for (const row of rows) {
      const matchesText = `${row.dataset.statement} ${row.textContent}`.toLowerCase().includes(query);
      const matchesArea = !area.value || area.value === 'all' || row.dataset.area === area.value;
      row.hidden = !(matchesText && matchesArea);
      if (!row.hidden) visible += 1;
    }
    count.textContent = `${visible} of ${rows.length} statements`;
    if (empty) empty.hidden = visible !== 0;
  }

  search.addEventListener('input', filter);
  area.addEventListener('change', filter);
  filter();
})();
