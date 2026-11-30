#!/usr/bin/env bash
# Contrôle 04 : le front charge la liste depuis l'API, et montre chargement et erreurs
# Poids : 1
# Le contrôle exécute la page dans un navigateur simulé (jsdom, installé dans un dossier temporaire),
# contre votre API lancée sur le port 3056 avec un fichier de données temporaire.
D=~/byte-layers/node/api-challenge
P=3056
[ -f "$D/front/index.html" ] || { echo "ÉCHEC : il n'y a pas de front/index.html dans $D."; exit 1; }
[ -f "$D/front/app.js" ] || { echo "ÉCHEC : il n'y a pas de front/app.js."; exit 1; }
E=$(node --check "$D/front/app.js" 2>&1) || { echo "ÉCHEC : front/app.js contient une erreur de syntaxe :"; echo "$E" | grep -m1 Error; exit 1; }
[ -d "$D/api/node_modules" ] || { echo "ÉCHEC : l'API n'est pas installée dans $D/api : faites d'abord la tâche 1."; exit 1; }
curl -s -m 1 -o /dev/null "http://127.0.0.1:$P/" && { echo "ÉCHEC : le port $P, que le contrôle utilise pour lancer votre API, est déjà pris."; exit 1; }
T=$(mktemp -d)
(cd "$D/api" && PORT=$P DATA_FILE="$T/data.json" exec npm start --silent) > "$T/journal" 2>&1 &
PID=$!
killtree() { for c in $(pgrep -P "$1"); do killtree "$c"; done; kill "$1" 2>/dev/null; }
trap 'killtree $PID; wait $PID 2>/dev/null; rm -rf "$T"' EXIT
for _ in $(seq 1 60); do curl -s -m 1 -o /dev/null "http://127.0.0.1:$P/" && break; sleep 0.25; done
B="http://127.0.0.1:$P"
if [ "$(curl -s -o /dev/null -w '%{http_code}' "$B/tickets")" = "200" ]; then R=tickets
elif [ "$(curl -s -o /dev/null -w '%{http_code}' "$B/tools")" = "200" ]; then R=tools
else echo "ÉCHEC : l'API ne démarre pas, ou ni /tickets ni /tools ne répond : faites d'abord la tâche 1."; exit 1; fi
(cd "$T" && npm init -y >/dev/null && npm install jsdom@31.0.1 --no-audit --no-fund --loglevel=error >/dev/null 2>&1) || { echo "ÉCHEC : le contrôle n'a pas pu installer jsdom, qui simule la page : npm a-t-il accès au réseau ?"; exit 1; }
cat > "$T/check.mjs" <<'JS'
import { readFileSync } from 'node:fs';
import { createRequire } from 'node:module';
const { JSDOM, VirtualConsole } = createRequire(import.meta.url)('jsdom');
const [mode, dir, REAL, R] = process.argv.slice(2);
const DECLARED = 'http://localhost:3054';
const fail = (m) => { console.log('ÉCHEC : ' + m); process.exit(1); };
const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
async function until(test, ms = 3000) {
  const end = Date.now() + ms;
  while (Date.now() < end) { if (await test()) return true; await sleep(25); }
  return Boolean(await test());
}
const api = (path, init) => fetch(REAL + path, init);
const seed = R === 'tickets'
  ? [{ title: 'Imprimante bloquée', priority: 'high' }, { title: 'VPN très lent', priority: 'low' }]
  : [{ name: 'Perceuse à percussion', owner: 'Nadia' }, { name: 'Échelle télescopique', owner: 'Paul' }];
const label = (item) => item.title ?? item.name;
for (const item of seed) {
  const res = await api(`/${R}`, { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify(item) });
  if (res.status !== 201) fail(`l'API ne crée pas les éléments de départ du contrôle (POST /${R} répond ${res.status}) : faites d'abord les tâches 1 et 2.`);
}
const html = readFileSync(dir + '/index.html', 'utf8');
if (!/<script\b[^>]*\bsrc=["']?\.?\/?app\.js["']?/i.test(html)) fail('index.html ne charge pas app.js avec <script src="app.js">.');
const page = html.replace(/<script\b[^>]*\bsrc=["']?\.?\/?app\.js["']?[^>]*>\s*<\/script>/i, '');
const code = readFileSync(dir + '/app.js', 'utf8');
const jsonAnswer = (status, body) => new Response(JSON.stringify(body), { status, headers: { 'Content-Type': 'application/json' } });

async function open(override) {
  const requests = [], answers = [], errors = [];
  const vc = new VirtualConsole();
  vc.on('jsdomError', (e) => errors.push(e.message));
  const w = new JSDOM(page, { url: 'http://localhost:3055/', runScripts: 'outside-only', pretendToBeVisual: true, virtualConsole: vc }).window;
  w.fetch = async (url, options = {}) => {
    const href = String(url);
    const method = (options.method ?? 'GET').toUpperCase();
    const headers = new Headers(options.headers ?? {});
    const request = { method, href, path: href.replace(DECLARED, ''), headers, body: options.body };
    requests.push(request);
    if (!href.startsWith(DECLARED + '/')) { errors.push(`le front appelle ${href}, et non l'API sur ${DECLARED}`); throw new TypeError('Failed to fetch'); }
    const res = (override && (await override(request))) || (await fetch(REAL + request.path, { method, headers, body: options.body }));
    answers.push({ request, status: res.status, text: await res.clone().text() });
    return res;
  };
  w.confirm = () => true;
  w.alert = () => {};
  try { w.eval(code); } catch (e) { errors.push(e.message); }
  w.document.dispatchEvent(new w.Event('DOMContentLoaded'));
  w.dispatchEvent(new w.Event('load'));
  const d = w.document;
  const zone = () => d.querySelector('[role="status"], [aria-live]');
  if (!zone()) fail('index.html n\'a pas de zone d\'état (role="status" ou aria-live) pour le chargement et les erreurs.');
  const text = () => d.body.textContent;
  const why = () => (errors.length ? ` Erreur dans la page : ${errors[0]}` : '');
  return { w, d, requests, answers, errors, zone, text, why };
}
function holder(p, name) {
  const walker = p.d.createTreeWalker(p.d.body, p.w.NodeFilter.SHOW_TEXT);
  let node;
  while ((node = walker.nextNode())) {
    if (!node.textContent.includes(name) || node.parentElement.closest('form, [role="status"], [aria-live]')) continue;
    let el = node.parentElement;
    while (el && el !== p.d.body && !el.querySelector('button, input[type="checkbox"]')) el = el.parentElement;
    if (el && el !== p.d.body) return el;
  }
  return null;
}

async function list() {
  const slow = await open(async (r) => (r.method === 'GET' ? (await sleep(600), null) : null));
  await sleep(150);
  if (!slow.zone().textContent.trim()) fail(`pendant le chargement, la zone d'état est vide : affichez un message.${slow.why()}`);
  if (!(await until(() => seed.every((i) => slow.text().includes(label(i)))))) fail(`la page n'affiche pas les éléments renvoyés par GET /${R} (« ${label(seed[0])} », « ${label(seed[1])} »).${slow.why()}`);
  const broken = await open((r) => (r.method === 'GET' ? jsonAnswer(500, { error: 'Panne simulée par le contrôle' }) : null));
  if (!(await until(() => broken.zone().textContent.includes('Panne simulée par le contrôle')))) fail(`quand l'API répond 500 avec { "error": "Panne simulée par le contrôle" }, la zone d'état devrait afficher ce message ; elle affiche « ${broken.zone().textContent.trim()} ». Testez-vous response.ok ?${broken.why()}`);
  if (seed.some((i) => broken.text().includes(label(i)))) fail('quand l\'API répond une erreur, la page affiche quand même des éléments.');
  const down = await open(() => { throw new TypeError('Failed to fetch'); });
  await sleep(300);
  if (!(await until(() => down.zone().textContent.trim()))) fail(`quand l'API est arrêtée, la zone d'état reste vide : attrapez l'erreur et affichez-la.${down.why()}`);
}

async function actions() {
  const p = await open();
  if (!(await until(() => seed.every((i) => p.text().includes(label(i)))))) fail(`la page n'affiche pas la liste : faites d'abord la tâche 4.${p.why()}`);
  const form = p.d.querySelector('form');
  if (!form) fail('la page n\'a pas de formulaire de création.');
  const fields = [...form.querySelectorAll('input:not([type]), input[type="text"], input[type="search"], textarea')];
  const name = `Contrôle ${Date.now()}`;
  const fill = (empty) => {
    for (const f of fields) f.value = empty ? '' : (['title', 'name'].includes(f.name) || f === fields[0] ? name : 'verify');
    const event = new p.w.Event('submit', { bubbles: true, cancelable: true });
    form.dispatchEvent(event);
    return event;
  };
  if (!fill(false).defaultPrevented) fail('l\'envoi du formulaire n\'appelle pas preventDefault() : la page se rechargerait.');
  if (!(await until(() => p.requests.some((r) => r.method === 'POST' && r.path === `/${R}`)))) fail(`le formulaire n'envoie pas de POST /${R}.${p.why()}`);
  const post = p.requests.find((r) => r.method === 'POST');
  if (!(post.headers.get('content-type') ?? '').includes('application/json')) fail("le POST n'a pas l'en-tête Content-Type: application/json.");
  try { JSON.parse(post.body); } catch { fail('le corps du POST n\'est pas du JSON : utilisez JSON.stringify.'); }
  if (!(await until(() => holder(p, name)))) fail(`après l'ajout, la page n'affiche pas « ${name} » sur une ligne qui a ses boutons.${p.why()}`);
  const created = (await (await api(`/${R}`)).json()).find((i) => label(i) === name);
  if (!created) fail("l'API n'a pas enregistré l'élément envoyé.");
  const seen = p.answers.length;
  fill(true);
  if (!(await until(() => p.answers.slice(seen).some((a) => a.status === 400)))) fail(`un formulaire vide n'atteint pas l'API, ou l'API ne le refuse pas en 400.${p.why()}`);
  const refusal = p.answers.slice(seen).find((a) => a.status === 400);
  const words = [];
  JSON.parse(refusal.text, (k, v) => { if (typeof v === 'string' && v.length >= 3) words.push(v); return v; });
  if (!(await until(() => words.some((s) => p.zone().textContent.includes(s))))) fail(`quand l'API refuse le formulaire (400 ${refusal.text.slice(0, 120)}), la zone d'état devrait afficher son message ; elle affiche « ${p.zone().textContent.trim()} ».`);
  const row = holder(p, name);
  const modify = [...row.querySelectorAll('button, input[type="checkbox"]')].find((b) => !/supprim/i.test(b.textContent));
  if (!modify) fail(`la ligne de « ${name} » n'a pas d'action qui modifie (un bouton autre que Supprimer, ou une case à cocher).`);
  modify.click();
  if (!(await until(() => p.requests.some((r) => r.method === 'PUT' && r.path === `/${R}/${created.id}`)))) fail(`l'action de modification n'envoie pas de PUT /${R}/${created.id}.${p.why()}`);
  const put = p.requests.find((r) => r.method === 'PUT');
  let body;
  try { body = JSON.parse(put.body); } catch { fail('le corps du PUT n\'est pas du JSON.'); }
  if (label(body) !== name || (R === 'tickets' ? !body.priority : !body.owner)) fail(`le PUT doit envoyer l'élément complet : ${put.body}`);
  let after;
  const changed = await until(async () => { after = await (await api(`/${R}/${created.id}`)).json(); return R === 'tickets' ? after.status === 'closed' : after.available === false; });
  if (!changed) fail(`après le PUT, l'élément devrait être ${R === 'tickets' ? 'clos (status: closed)' : 'prêté (available: false)'} : ${JSON.stringify(after)}`);
  const del = [...(holder(p, name)?.querySelectorAll('button') ?? [])].find((b) => /supprim/i.test(b.textContent));
  if (!del) fail(`la ligne de « ${name} » n'a pas de bouton Supprimer.`);
  del.click();
  if (!(await until(() => p.requests.some((r) => r.method === 'DELETE' && r.path === `/${R}/${created.id}`)))) fail(`le bouton Supprimer n'envoie pas de DELETE /${R}/${created.id}.${p.why()}`);
  if (!(await until(() => !p.text().includes(name)))) fail(`après la suppression, « ${name} » est encore affiché.`);
  if (!(await until(async () => (await api(`/${R}/${created.id}`)).status === 404))) fail("l'API a encore l'élément supprimé.");
}

await (mode === 'list' ? list() : actions());
JS
node "$T/check.mjs" list "$D/front" "$B" "$R" || exit 1
echo "Contrôle 04 réussi : la page affiche la liste, son chargement et les erreurs de l'API."
