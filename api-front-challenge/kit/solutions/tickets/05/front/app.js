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
    for (const text of [item.title, item.priority, item.status]) {
      const cell = document.createElement('td');
      cell.textContent = text;
      row.append(cell);
    }

    const actions = document.createElement('td');
    if (item.status === 'open') {
      const toggle = document.createElement('button');
      toggle.type = 'button';
      toggle.textContent = 'Clore';
      toggle.addEventListener('click', () => update(item.id, { title: item.title, priority: item.priority, status: 'closed' }));
      actions.append(toggle);
    }
    const del = document.createElement('button');
    del.type = 'button';
    del.textContent = 'Supprimer';
    del.addEventListener('click', () => remove(item.id));
    actions.append(del);
    row.append(actions);
    tbody.append(row);
  }
}

async function loadItems() {
  showStatus('Chargement…', 'loading');
  try {
    render(await request('/tickets'));
    showStatus('');
  } catch (err) {
    showStatus(`Impossible de charger la liste : ${err.message}`, 'error');
  }
}

const form = document.querySelector('#create-form');

form.addEventListener('submit', async (event) => {
  event.preventDefault();
  const data = Object.fromEntries(new FormData(form));
  try {
    await request('/tickets', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(data),
    });
    form.reset();
    await loadItems();
  } catch (err) {
    showStatus(`Ajout refusé : ${err.message}`, 'error');
  }
});

async function update(id, body) {
  try {
    await request(`/tickets/${id}`, {
      method: 'PUT',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(body),
    });
    await loadItems();
  } catch (err) {
    showStatus(`Modification refusée : ${err.message}`, 'error');
  }
}

async function remove(id) {
  try {
    await request(`/tickets/${id}`, { method: 'DELETE' });
    await loadItems();
  } catch (err) {
    showStatus(`Suppression refusée : ${err.message}`, 'error');
  }
}

loadItems();
