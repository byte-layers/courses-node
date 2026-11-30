const API = 'http://localhost:3052';

const tbody = document.querySelector('#loans');
const statusLine = document.querySelector('#status');
const summary = document.querySelector('#summary');
const form = document.querySelector('#loan-form');
const tabs = document.querySelectorAll('[data-filter]');

let loans = [];
let filter = 'all';

function showStatus(message, kind = '') {
  statusLine.textContent = message;
  statusLine.className = kind;
}

async function request(path, options = {}) {
  const response = await fetch(API + path, options);
  if (!response.ok) {
    const body = await response.json().catch(() => ({}));
    const details = (body.issues ?? []).map((i) => `${i.field} : ${i.message}`).join(', ');
    const nest = [body.message].flat().filter(Boolean).join(', ');
    throw new Error(details || nest || body.error || `erreur HTTP ${response.status}`);
  }
  return response.status === 204 ? null : response.json();
}

function isLate(loan) {
  const today = new Date().toISOString().slice(0, 10);
  return !loan.returned && loan.dueDate < today;
}

function visible(loan) {
  if (filter === 'current') return !loan.returned;
  if (filter === 'late') return isLate(loan);
  if (filter === 'returned') return loan.returned;
  return true;
}

function render() {
  tbody.replaceChildren();
  for (const loan of loans.filter(visible)) {
    const row = document.createElement('tr');
    if (isLate(loan)) row.classList.add('late');
    if (loan.returned) row.classList.add('returned');

    for (const text of [loan.title, loan.borrower, loan.dueDate]) {
      const cell = document.createElement('td');
      cell.textContent = text;
      row.append(cell);
    }

    const returnedCell = document.createElement('td');
    const box = document.createElement('input');
    box.type = 'checkbox';
    box.checked = loan.returned;
    box.addEventListener('change', () => toggleReturned(loan));
    returnedCell.append(box);

    const actionCell = document.createElement('td');
    const del = document.createElement('button');
    del.type = 'button';
    del.textContent = 'Supprimer';
    del.addEventListener('click', () => deleteLoan(loan));
    actionCell.append(del);

    row.append(returnedCell, actionCell);
    tbody.append(row);
  }
  const late = loans.filter(isLate).length;
  summary.textContent = `${loans.length} emprunt(s), dont ${late} en retard`;
}

async function loadLoans() {
  showStatus('Chargement des emprunts…', 'loading');
  try {
    loans = await request('/loans');
    render();
    showStatus('');
  } catch (err) {
    showStatus(`Impossible de charger les emprunts : ${err.message}`, 'error');
  }
}

form.addEventListener('submit', async (event) => {
  event.preventDefault();
  const data = Object.fromEntries(new FormData(form));
  const button = form.querySelector('button');
  button.disabled = true;
  try {
    const loan = await request('/loans', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(data),
    });
    loans.push(loan);
    render();
    form.reset();
    showStatus(`Emprunt n° ${loan.id} ajouté.`);
  } catch (err) {
    showStatus(`Emprunt refusé : ${err.message}`, 'error');
  } finally {
    button.disabled = false;
  }
});

async function toggleReturned(loan) {
  const { id, ...fields } = loan;
  try {
    const updated = await request(`/loans/${id}`, {
      method: 'PUT',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ ...fields, returned: !loan.returned }),
    });
    loans = loans.map((l) => (l.id === id ? updated : l));
    showStatus('');
  } catch (err) {
    showStatus(`Modification refusée : ${err.message}`, 'error');
  }
  render();
}

async function deleteLoan(loan) {
  if (!confirm(`Supprimer l'emprunt de « ${loan.title} » ?`)) return;
  try {
    await request(`/loans/${loan.id}`, { method: 'DELETE' });
    loans = loans.filter((l) => l.id !== loan.id);
    render();
    showStatus('');
  } catch (err) {
    showStatus(`Suppression refusée : ${err.message}`, 'error');
  }
}

for (const tab of tabs) {
  tab.addEventListener('click', () => {
    filter = tab.dataset.filter;
    for (const t of tabs) t.setAttribute('aria-pressed', String(t === tab));
    render();
  });
}

loadLoans();
