const API = 'http://localhost:3052';

const tbody = document.querySelector('#loans');
const statusLine = document.querySelector('#status');

let loans = [];

function showStatus(message, kind = '') {
  statusLine.textContent = message;
  statusLine.className = kind;
}

async function request(path, options = {}) {
  const response = await fetch(API + path, options);
  if (!response.ok) {
    const body = await response.json().catch(() => ({}));
    const details = (body.issues ?? []).map((i) => `${i.field} : ${i.message}`).join(', ');
    throw new Error(details || body.error || `erreur HTTP ${response.status}`);
  }
  return response.status === 204 ? null : response.json();
}

function render() {
  tbody.replaceChildren();
  for (const loan of loans) {
    const row = document.createElement('tr');
    for (const text of [loan.title, loan.borrower, loan.dueDate]) {
      const cell = document.createElement('td');
      cell.textContent = text;
      row.append(cell);
    }
    tbody.append(row);
  }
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

loadLoans();
