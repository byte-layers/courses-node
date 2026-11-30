const API = 'http://localhost:3052';

const tbody = document.querySelector('#loans');

let loans = [];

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
  const response = await fetch(`${API}/loans`);
  loans = await response.json();
  render();
}

loadLoans();
