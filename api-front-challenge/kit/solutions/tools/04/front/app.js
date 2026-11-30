const API = 'http://localhost:3054';

const tbody = document.querySelector('#items');
const statusLine = document.querySelector('#status');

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

function render(items) {
  tbody.replaceChildren();
  for (const item of items) {
    const row = document.createElement('tr');
    for (const text of [item.name, item.owner, item.available ? 'oui' : 'prêté']) {
      const cell = document.createElement('td');
      cell.textContent = text;
      row.append(cell);
    }
    tbody.append(row);
  }
}

async function loadItems() {
  showStatus('Chargement…', 'loading');
  try {
    render(await request('/tools'));
    showStatus('');
  } catch (err) {
    showStatus(`Impossible de charger la liste : ${err.message}`, 'error');
  }
}

loadItems();
