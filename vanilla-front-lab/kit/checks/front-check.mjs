// Contrôle du lab « Un front sans framework » : exécute front/app.js dans une page simulée (jsdom),
// contre une copie de l'API du kit lancée sur le port 3059 avec un fichier de données temporaire.
// Usage : node front-check.mjs <étape 02 à 07>
// Le contrôle installe jsdom dans un dossier temporaire (avec le cache npm de l'utilisateur), puis l'efface.
import { spawn, execFileSync } from 'node:child_process';
import { cpSync, existsSync, mkdtempSync, readFileSync, rmSync } from 'node:fs';
import { createRequire } from 'node:module';
import { homedir, tmpdir } from 'node:os';
import { join } from 'node:path';

const step = process.argv[2];
const LAB = join(homedir(), 'byte-layers', 'node', 'front-vanilla');
const FRONT = join(LAB, 'front');
const API_DIR = join(LAB, 'api');
const DECLARED = 'http://localhost:3052';
const PORT = 3059;
const REAL = `http://localhost:${PORT}`;
const tmp = mkdtempSync(join(tmpdir(), 'bl-front-check-'));
let server;

function done(code, message) {
  console.log(message);
  if (server) server.kill();
  rmSync(tmp, { recursive: true, force: true });
  process.exit(code);
}
const fail = (message) => done(1, message);
const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
async function until(test, ms = 3000) {
  const end = Date.now() + ms;
  while (Date.now() < end) {
    if (await test()) return true;
    await sleep(25);
  }
  return Boolean(await test());
}

if (!existsSync(join(FRONT, 'app.js'))) fail("front/app.js n'existe pas encore.");
if (!existsSync(join(API_DIR, 'src', 'server.js'))) fail("L'API du kit n'est pas dans ~/byte-layers/node/front-vanilla/api : reprenez l'étape 01.");

// jsdom, dans un dossier temporaire
try {
  execFileSync('npm', ['init', '-y'], { cwd: tmp, stdio: 'ignore' });
  execFileSync('npm', ['install', 'jsdom@31.0.1', '--no-audit', '--no-fund', '--loglevel=error'], { cwd: tmp, stdio: 'ignore' });
} catch {
  fail("Le contrôle n'a pas pu installer jsdom, qui simule la page : npm a-t-il accès au réseau ?");
}
const { JSDOM, VirtualConsole } = createRequire(join(tmp, 'package.json'))('jsdom');

// la copie de l'API, sur des données temporaires
const dataFile = join(tmp, 'loans.json');
cpSync(join(API_DIR, 'data', 'loans.json'), dataFile);
server = spawn(process.execPath, ['--env-file-if-exists=.env', 'src/server.js'], {
  cwd: API_DIR,
  env: { ...process.env, PORT: String(PORT), LOANS_FILE: dataFile, API_DELAY_MS: '0' },
  stdio: 'ignore',
});
const api = async (path, init) => fetch(REAL + path, init);
if (!(await until(async () => (await api('/health').catch(() => null))?.ok, 5000))) {
  fail(`La copie de l'API du kit ne démarre pas sur le port ${PORT} : ce port est-il pris ?`);
}
const apiLoans = async () => (await api('/loans')).json();

const html = readFileSync(join(FRONT, 'index.html'), 'utf8').replace(/<script\b[^>]*\bsrc=["']?\.?\/?app\.js["']?[^>]*>\s*<\/script>/i, '');
const code = readFileSync(join(FRONT, 'app.js'), 'utf8');

// une page : app.js exécuté, fetch passé à la copie de l'API et noté
async function openPage(override) {
  const requests = [];
  const errors = [];
  const vc = new VirtualConsole();
  vc.on('jsdomError', (e) => errors.push(e.message));
  const dom = new JSDOM(html, { url: 'http://localhost:3053/', runScripts: 'outside-only', pretendToBeVisual: true, virtualConsole: vc });
  const w = dom.window;
  w.fetch = async (url, options = {}) => {
    const href = String(url);
    const method = (options.method ?? 'GET').toUpperCase();
    const headers = new Headers(options.headers ?? {});
    const request = { method, url: href, path: href.replace(DECLARED, ''), headers, body: options.body };
    requests.push(request);
    if (!href.startsWith(DECLARED + '/')) {
      errors.push(`le front appelle ${href} : l'API du kit est ${DECLARED}`);
      throw new TypeError('Failed to fetch');
    }
    const answer = override && (await override(request));
    if (answer) return answer;
    return fetch(REAL + request.path, { method, headers, body: options.body });
  };
  w.confirm = () => true;
  w.alert = () => {};
  try {
    w.eval(code);
  } catch (e) {
    errors.push(e.message);
  }
  w.document.dispatchEvent(new w.Event('DOMContentLoaded'));
  w.dispatchEvent(new w.Event('load'));
  const d = w.document;
  return {
    w, d, requests, errors,
    rows: () => [...d.querySelectorAll('#loans tr')],
    rowOf: (title) => [...d.querySelectorAll('#loans tr')].find((tr) => tr.textContent.includes(title)),
    status: () => d.querySelector('#status'),
    why: () => (errors.length ? ` Erreur dans la page : ${errors[0]}` : ''),
  };
}

function submit(p, values) {
  const form = p.d.querySelector('#loan-form');
  for (const [name, value] of Object.entries(values)) form.elements[name].value = value;
  const event = new p.w.Event('submit', { bubbles: true, cancelable: true });
  form.dispatchEvent(event);
  return event;
}
const jsonError = (status, body) => new Response(JSON.stringify(body), { status, headers: { 'Content-Type': 'application/json' } });
const today = () => [new Date().toISOString().slice(0, 10), new Date().toLocaleDateString('sv-SE')];

async function checkList() {
  const loans = await apiLoans();
  const p = await openPage();
  const ok = await until(() => p.rows().length === loans.length && loans.every((l) => p.d.querySelector('#loans').textContent.includes(l.title)));
  if (!ok) fail(`La page devrait afficher ${loans.length} lignes dans #loans, une par emprunt de l'API, avec leur titre ; elle en affiche ${p.rows().length}.${p.why()}`);
  if (!p.requests.some((r) => r.method === 'GET' && r.path === '/loans')) fail('La page n\'a pas demandé GET /loans.');
  return p;
}

async function checkStates() {
  let slow = await openPage(async (r) => (r.method === 'GET' && r.path === '/loans' ? (await sleep(600), null) : null));
  await sleep(150);
  const s = slow.status();
  if (!s || !s.textContent.trim() || !s.classList.contains('loading')) fail(`Pendant le chargement, #status devrait afficher un message avec la classe loading ; il affiche « ${s?.textContent ?? ''} » (classe « ${s?.className ?? ''} »).${slow.why()}`);
  if (!(await until(() => slow.rows().length > 0 && !slow.status().classList.contains('error')))) fail(`Après le chargement, la liste devrait s'afficher, sans erreur.${slow.why()}`);
  const broken = await openPage((r) => (r.path === '/loans' ? jsonError(500, { error: 'Panne simulée par le contrôle' }) : null));
  if (!(await until(() => broken.status().classList.contains('error') && broken.status().textContent.includes('Panne simulée par le contrôle')))) {
    fail(`Quand l'API répond 500 avec { "error": "Panne simulée par le contrôle" }, #status devrait afficher ce message avec la classe error ; il affiche « ${broken.status().textContent} ». Testez-vous response.ok ?${broken.why()}`);
  }
  const down = await openPage(() => { throw new TypeError('Failed to fetch'); });
  if (!(await until(() => down.status().classList.contains('error') && down.status().textContent.includes('Failed to fetch')))) {
    fail(`Quand l'API est arrêtée, #status devrait afficher l'erreur (Failed to fetch) avec la classe error ; il affiche « ${down.status().textContent} ».${down.why()}`);
  }
}

async function preflight(method) {
  const res = await api('/loans/1', { method: 'OPTIONS', headers: { Origin: 'http://localhost:3053', 'Access-Control-Request-Method': method, 'Access-Control-Request-Headers': 'content-type' } });
  const allowed = res.headers.get('access-control-allow-methods') ?? '';
  if (res.status !== 204 || res.headers.get('access-control-allow-origin') !== 'http://localhost:3053' || !allowed.includes(method)) {
    fail(`L'API, lancée avec votre api/.env, n'accepte pas la pré-vérification d'un ${method} venu de http://localhost:3053 : api/.env contient-il CORS_ORIGIN=http://localhost:3053 ?`);
  }
}

async function checkCreate() {
  await preflight('POST');
  const p = await checkList();
  const before = p.rows().length;
  const title = `Contrôle ${Date.now()}`;
  const event = submit(p, { title, borrower: 'verify', dueDate: '2099-01-31' });
  if (!event.defaultPrevented) fail(`L'envoi du formulaire n'appelle pas event.preventDefault() : la page se rechargerait.${p.why()}`);
  if (!(await until(() => p.requests.some((r) => r.method === 'POST' && r.path === '/loans')))) fail(`Le formulaire n'envoie pas de POST /loans.${p.why()}`);
  const post = p.requests.find((r) => r.method === 'POST');
  if (!(post.headers.get('content-type') ?? '').includes('application/json')) fail("Le POST n'a pas l'en-tête Content-Type: application/json : l'API ne lirait pas le corps.");
  let body;
  try { body = JSON.parse(post.body); } catch { fail('Le corps du POST n\'est pas du JSON : utilisez JSON.stringify.'); }
  if (body.title !== title) fail(`Le corps du POST ne contient pas le titre saisi : ${post.body}`);
  if (!(await until(() => p.rows().length === before + 1 && p.rowOf(title)))) fail(`Après un ajout réussi, le tableau devrait avoir une ligne de plus, avec « ${title} ».${p.why()}`);
  if (!(await apiLoans()).some((l) => l.title === title)) fail("L'API n'a pas enregistré l'emprunt envoyé.");
  submit(p, { title: '', borrower: '', dueDate: '' });
  if (!(await until(() => p.status().classList.contains('error') && p.status().textContent.includes('le titre est obligatoire')))) {
    fail(`Un envoi vide est refusé par l'API (400) : #status devrait afficher son message, « le titre est obligatoire », avec la classe error ; il affiche « ${p.status().textContent} ».${p.why()}`);
  }
}

async function checkUpdateDelete() {
  await preflight('PUT');
  await preflight('DELETE');
  const p = await checkList();
  const loan = (await apiLoans()).find((l) => !l.returned);
  if (!loan) fail("Les données de l'API n'ont aucun emprunt en cours : remettez celles du kit.");
  const box = p.rowOf(loan.title)?.querySelector('input[type="checkbox"]');
  if (!box) fail(`La ligne de « ${loan.title} » n'a pas de case à cocher.`);
  box.click();
  if (!(await until(() => p.requests.some((r) => r.method === 'PUT' && r.path === `/loans/${loan.id}`)))) fail(`Cocher la case de « ${loan.title} » n'envoie pas de PUT /loans/${loan.id}.${p.why()}`);
  const put = p.requests.find((r) => r.method === 'PUT');
  let body;
  try { body = JSON.parse(put.body); } catch { fail('Le corps du PUT n\'est pas du JSON.'); }
  if (body.returned !== true || body.title !== loan.title) fail(`Le PUT devrait envoyer l'emprunt complet, avec returned à true : ${put.body}`);
  if (!(await until(async () => (await (await api(`/loans/${loan.id}`)).json()).returned === true))) fail("L'API n'a pas enregistré l'emprunt rendu.");
  const button = [...(p.rowOf(loan.title)?.querySelectorAll('button') ?? [])].find((b) => /supprimer/i.test(b.textContent)) ?? p.rowOf(loan.title)?.querySelector('button');
  if (!button) fail(`La ligne de « ${loan.title} » n'a pas de bouton Supprimer.`);
  button.click();
  if (!(await until(() => p.requests.some((r) => r.method === 'DELETE' && r.path === `/loans/${loan.id}`)))) fail(`Le bouton Supprimer n'envoie pas de DELETE /loans/${loan.id}.${p.why()}`);
  if (!(await until(() => !p.rowOf(loan.title)))) fail(`Après la suppression, la ligne de « ${loan.title} » devrait disparaître du tableau.${p.why()}`);
  if ((await api(`/loans/${loan.id}`)).status !== 404) fail("L'API a encore l'emprunt supprimé.");
}

async function checkFilters() {
  const p = await checkList();
  const loans = await apiLoans();
  const lates = today().map((day) => loans.filter((l) => !l.returned && l.dueDate < day).length);
  const tab = (name) => p.d.querySelector(`[data-filter="${name}"]`);
  for (const name of ['all', 'current', 'late', 'returned']) if (!tab(name)) fail(`La page n'a pas d'onglet [data-filter="${name}"].`);
  tab('late').click();
  if (!(await until(() => lates.includes(p.rows().length)))) fail(`L'onglet En retard devrait montrer ${lates[0]} ligne(s) ; il en montre ${p.rows().length}.${p.why()}`);
  if (tab('late').getAttribute('aria-pressed') !== 'true' || tab('all').getAttribute('aria-pressed') !== 'false') fail("L'onglet cliqué devrait avoir aria-pressed=\"true\", les autres \"false\".");
  tab('returned').click();
  const returned = loans.filter((l) => l.returned).length;
  if (!(await until(() => p.rows().length === returned))) fail(`L'onglet Rendus devrait montrer ${returned} ligne(s) ; il en montre ${p.rows().length}.`);
  tab('all').click();
  if (!(await until(() => p.rows().length === loans.length))) fail(`L'onglet Tous devrait montrer les ${loans.length} emprunts.`);
  const summary = p.d.querySelector('#summary')?.textContent ?? '';
  if (!lates.some((n) => summary.includes(`${loans.length} emprunt(s), dont ${n} en retard`))) fail(`#summary devrait afficher « ${loans.length} emprunt(s), dont ${lates[0]} en retard » ; il affiche « ${summary} ».`);
  if (p.requests.filter((r) => r.method === 'GET').length !== 1) fail('Les onglets ne devraient envoyer aucune requête : filtrez la variable loans.');
  if (!p.rows().some((tr) => tr.classList.contains('late')) && lates[0] > 0) fail('Les lignes en retard devraient avoir la classe late.');
}

async function checkNestFormat() {
  const nest = { message: ['le titre est obligatoire', 'la date doit être au format AAAA-MM-JJ'], error: 'Bad Request', statusCode: 400 };
  const p = await openPage((r) => (r.method === 'POST' ? jsonError(400, nest) : null));
  await until(() => p.rows().length > 0);
  submit(p, { title: 'x', borrower: 'y', dueDate: '2099-01-31' });
  if (!(await until(() => p.status().textContent.includes('le titre est obligatoire') && p.status().textContent.includes('la date doit être au format AAAA-MM-JJ')))) {
    fail(`Avec la réponse 400 de NestJS, { "message": [...] }, #status devrait afficher ses messages ; il affiche « ${p.status().textContent} ».${p.why()}`);
  }
}

const checks = { '02': checkList, '03': checkStates, '04': checkCreate, '05': checkUpdateDelete, '06': checkFilters, '07': checkNestFormat };
if (!checks[step]) fail(`Étape inconnue : ${step}`);
await checks[step]();
done(0, 'ok');
