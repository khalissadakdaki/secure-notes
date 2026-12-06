const $ = (id) => document.getElementById(id);

async function api(path, opts = {}) {
  const res = await fetch(path, { headers: { 'Content-Type': 'application/json' }, ...opts });
  if (res.status === 204) return null;
  const data = await res.json();
  if (!res.ok) throw new Error(data.error || 'Erreur serveur');
  return data;
}

function row(n) {
  const li = document.createElement('li');
  const body = document.createElement('div'); body.className = 'body';
  const t = document.createElement('div'); t.className = 't'; t.textContent = n.title;
  body.append(t);
  if (n.content) { const c = document.createElement('div'); c.className = 'c'; c.textContent = n.content; body.append(c); }
  const d = document.createElement('div'); d.className = 'd'; d.textContent = n.created_at; body.append(d);
  const del = document.createElement('button'); del.className = 'del'; del.textContent = '✕'; del.setAttribute('aria-label', 'Supprimer');
  del.addEventListener('click', async () => { await api('/api/notes/' + n.id, { method: 'DELETE' }); load(); });
  li.append(body, del);
  return li;
}

async function load() {
  const notes = await api('/api/notes');
  $('list').replaceChildren(...notes.map(row));
  $('empty').hidden = notes.length > 0;
}

$('form').addEventListener('submit', async (e) => {
  e.preventDefault();
  $('err').textContent = '';
  try {
    await api('/api/notes', { method: 'POST', body: JSON.stringify({ title: $('title').value, content: $('content').value }) });
    $('title').value = ''; $('content').value = '';
    load();
  } catch (err) { $('err').textContent = err.message; }
});

async function status() {
  try {
    const [h, i] = await Promise.all([api('/health'), api('/api/info')]);
    $('dot').className = 'dot ' + (h.status === 'ok' ? 'ok' : 'ko');
    $('status').textContent = 'En ligne · ' + (i.version === 'dev' ? 'dev' : 'build #' + i.version);
  } catch { $('dot').className = 'dot ko'; $('status').textContent = 'Hors ligne'; }
}
load(); status(); setInterval(status, 15000);
