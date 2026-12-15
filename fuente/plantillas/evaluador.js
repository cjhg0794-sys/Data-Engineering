/* DE Lab · manual del evaluador (vanilla JS, offline). CONFIDENCIAL: contiene claves de respuesta. */
(function () {
  'use strict';
  const D = JSON.parse(document.getElementById('data').textContent);
  const H = window.DE, esc = H.esc, md = H.md, inline = H.inline;
  H.setGlossary(D.glosario);
  const E = H.makeStore('evaluador.v1');
  H.applyTheme(E.get('theme', 'auto'));
  const app = document.getElementById('app');
  const MOD = D.programa.modalidades, TIPO = D.programa.tipos;
  const PTS = D.programa.rubrica.puntos, CRIT = D.programa.rubrica.criterios;
  let CUR = '';

  const two = (n) => (n < 10 ? '0' : '') + n;
  const pk = (n) => (n === 0 ? 'sala' : 'p' + two(n));
  const meta = (n) => D.mapa.find((p) => p.n === n);
  const pack = (n) => { const x = D.proyectos[pk(n)]; return x ? x.evaluador : null; };
  const sc = (t) => 'var(--s' + (t || 1) + ')';
  const lang = () => E.get('lang', 'both');
  const AREAS = Array.from(new Set(D.banco.map((q) => q.area)));
  const TIPOS_Q = { concepto: 'Concepto', escenario: 'Escenario', tradeoff: 'Trade-off', depuracion: 'Depuración', diseno: 'Diseño', conducta: 'Conducta' };

  /* ---------- cálculo de calificaciones ---------- */
  function calc(n) {
    const p = pack(n), g = E.get('g.' + pk(n), {}) || {};
    if (!p) return null;
    const pipe = p.checklist.reduce((a, c) => a + Math.min(c.pts, Math.max(0, parseFloat((g.pipe || {})[c.id]) || 0)), 0);
    const comp = CRIT.reduce((a, c) => a + (PTS[(g.crit || {})[c.id]] || 0), 0);
    const core = p.conceptos_nucleo.map((c) => ({ k: c.k, nombre: c.nombre, insignia: c.insignia, l: parseInt((g.core || {})[c.k], 10) || 0 }));
    const rated = pipe > 0 || comp > 0 || core.some((c) => c.l);
    const allCore = core.length > 0 && core.every((c) => c.l >= 3);
    const total = Math.round(pipe * 10) / 10 + comp;
    return { pipe: Math.round(pipe * 10) / 10, comp, total, core, rated, pass: total >= 70 && allCore, critOk: CRIT.every((c) => (g.crit || {})[c.id]) };
  }
  const badges = (n) => { const c = calc(n); return c ? c.core.filter((x) => x.l >= 3).map((x) => x.insignia) : []; };

  /* ---------- UI común ---------- */
  const nl = (href, ico, txt, on) => `<a href="${href}" class="${on ? 'on' : ''}"><span>${ico}</span><span>${txt}</span></a>`;
  function side() {
    let h = '<div class="brand"><div class="logo">🔒</div><div><strong>DE Lab</strong><small>Manual del evaluador</small></div></div><nav class="nav">';
    h += nl('#/', '🏠', 'Resumen', CUR === '') + nl('#/politica', '⚖️', 'Rúbrica y política', CUR === 'politica') + nl('#/reuniones', '🗓️', 'Reuniones y guion', CUR === 'reuniones') + nl('#/banco', '❓', 'Banco de preguntas', CUR === 'banco') + nl('#/cartas', '🃏', 'Cartas de restricción', CUR === 'cartas') + nl('#/examenes', '📝', 'Exámenes de temporada', CUR === 'examenes') + nl('#/libro', '📒', 'Libro de calificaciones', CUR === 'libro');
    h += '<div class="navsec"><span>Paquetes por misión</span></div>';
    h += nl('#/p/0', '🛠️', 'Sala de máquinas', CUR === 'p/0');
    D.programa.temporadas.forEach((t) => {
      h += `<div class="navsec" style="--sc:${sc(t.n)}"><span class="sdot"></span>T${t.n} · ${esc(t.nombre)}</div>`;
      D.mapa.filter((p) => p.temporada === t.n).forEach((p) => {
        const c = pack(p.n) ? calc(p.n) : null, st = !pack(p.n) ? 'soon' : (c && c.rated ? (c.pass ? 'done' : 'wip') : 'todo');
        h += `<a href="#/p/${p.n}" class="${CUR === 'p/' + p.n ? 'on' : ''}" style="--sc:${sc(t.n)}"><span class="pdot st-${st}">${st === 'done' ? '✓' : ''}</span><span>${two(p.n)} · ${esc(p.titulo)}</span></a>`;
      });
    });
    return h + '</nav><div class="side-f"><button class="btn sm" data-act="theme" type="button">🌓 Tema</button></div>';
  }
  const banner = () => '<div class="banner" role="note">🔒 Solo para el evaluador: este archivo contiene claves de respuesta. No lo compartas con el estudiante.</div>';
  const modChips = (m) => (m.modalidad || []).map((id) => MOD[id] ? `<span class="chip">${MOD[id].icono} ${esc(MOD[id].nombre)}</span>` : '').join('');
  const langBar = () => `<div class="row"><small>Idioma de las preguntas:</small>${[['both', 'EN + ES'], ['en', 'Solo EN (modo entrevista)'], ['es', 'Solo ES']].map((o) => `<button class="btn sm${lang() === o[0] ? ' primary' : ''}" data-act="lang" data-v="${o[0]}" type="button">${o[1]}</button>`).join('')}</div>`;

  function qCard(q) {
    const l = lang(), a = E.get('asked.' + q.id, null);
    const en = q.en && l !== 'es' ? `<p class="en">${inline(q.en)}</p>` : '';
    const es = (l !== 'en' || !q.en) ? `<p class="es">${inline(q.es)}</p>` : '';
    return `<article class="q" id="q-${q.id}"><header><span class="chip"><strong>${esc(q.id)}</strong></span><span class="chip">${esc(q.area || 'Proyecto')}</span><span class="chip">${esc(TIPOS_Q[q.tipo] || q.tipo)}</span>${(q.proyectos || []).length ? `<span class="chip">Misiones: ${q.proyectos.join(', ')}</span>` : ''}</header>
      ${en}${es}
      <details><summary>Cómo evaluar esta pregunta</summary><div class="qd"><p><strong>Qué mide.</strong> ${inline(q.intencion)}</p>
      <div class="anchors">${[1, 2, 3, 4].map((n) => `<div class="anc"><span class="lvl l${n}">Nivel ${n}</span><p>${inline(q.anclas[n])}</p></div>`).join('')}</div>
      ${(q.errores || []).length ? `<p><strong>Errores comunes</strong></p><ul>${q.errores.map((x) => '<li>' + inline(x) + '</li>').join('')}</ul>` : ''}
      ${(q.repreguntas || []).length ? `<p><strong>Repreguntas</strong> (sube o baja la profundidad según la respuesta)</p><ul>${q.repreguntas.map((x) => '<li>' + inline(x) + '</li>').join('')}</ul>` : ''}</div></details>
      <footer><small>Registrar nivel logrado:</small>${[1, 2, 3, 4].map((n) => `<button class="lvbtn${a && a.l === n ? ' on' : ''}" data-act="ask" data-q="${q.id}" data-l="${n}" type="button" aria-label="Nivel ${n}">${n}</button>`).join('')}${a ? `<small>· ${esc(a.d)}</small>` : ''}</footer></article>`;
  }
  const allQ = () => D.banco.concat(...Object.keys(D.proyectos).map((k) => (D.proyectos[k].evaluador.preguntas || []).map((q) => Object.assign({ area: 'Misión ' + k.replace('p', '').replace('sala', '00') }, q))));
  const findQ = (id) => allQ().find((q) => q.id === id);

  /* ---------- páginas ---------- */
  function renderHome() {
    const packs = Object.keys(D.proyectos).length;
    return `${banner()}<section class="hero"><div class="eyebrow">Manual del evaluador · nivel objetivo: mid-level</div><h1>Cómo evaluar sin regalar la respuesta</h1><p class="lead">${esc(D.programa.evaluador_lead)}</p>
      <div class="cta"><a class="btn primary" href="#/reuniones">Preparar una reunión</a><a class="btn" href="#/politica">Ver rúbrica</a><a class="btn" href="#/banco">Banco de preguntas</a></div></section>
      <div class="grid g3" style="margin-top:18px"><div class="card stat"><span class="big-n">${D.banco.length}</span><span class="muted">preguntas generales por área</span></div><div class="card stat"><span class="big-n">${packs}/26</span><span class="muted">paquetes de misión listos (Sala + 25)</span></div><div class="card stat"><span class="big-n">${D.programa.cartas.length}</span><span class="muted">cartas de restricción</span></div></div>
      <h2>Reglas de oro del evaluador</h2><div class="grid g2">${D.programa.reglas_evaluador.map((r) => `<div class="card"><strong>${r.i} ${esc(r.t)}</strong><p class="muted">${inline(r.d)}</p></div>`).join('')}</div>
      <h2>Flujo de una misión</h2><ol>${D.programa.flujo.map((x) => '<li>' + inline(x) + '</li>').join('')}</ol>`;
  }

  function renderPolitica() {
    const r = D.programa.rubrica;
    return `${banner()}<h1>⚖️ Rúbrica y política de calificación</h1>${md(D.programa.politica)}
      <h2>Escala de dominio (1–4)</h2><div class="grid g2">${r.escala.map((e, i) => `<div class="card"><span class="lvl l${i + 1}">Nivel ${i + 1}</span> <strong>${esc(e.t)}</strong><p class="muted">${inline(e.d)}</p></div>`).join('')}</div>
      <h2>Los 5 criterios de comprensión</h2><p class="muted">Cada criterio vale 2 / 5 / 8 / 10 puntos según el nivel (1 / 2 / 3 / 4). Máximo 50.</p>
      <div class="tblwrap"><table class="tbl"><thead><tr><th>Criterio</th><th>Nivel 1</th><th>Nivel 2</th><th>Nivel 3</th><th>Nivel 4</th></tr></thead><tbody>${r.criterios.map((c) => `<tr><td><strong>${esc(c.nombre)}</strong><br><small>${inline(c.guia)}</small></td>${[1, 2, 3, 4].map((n) => `<td>${inline(c.niveles[n])}</td>`).join('')}</tr>`).join('')}</tbody></table></div>`;
  }

  let tm = { left: 0, run: null, total: 0 };
  function renderReuniones() {
    const tabs = D.programa.reuniones;
    const sel = E.get('tabReu', tabs[0].id), cur = tabs.find((t) => t.id === sel) || tabs[0];
    return `${banner()}<h1>🗓️ Reuniones y guion</h1><div class="tabs">${tabs.map((t) => `<button class="btn${t.id === cur.id ? ' on' : ''}" data-act="tab" data-v="${t.id}" type="button">${esc(t.nombre)} · ${t.min} min</button>`).join('')}</div>
      <div class="card"><h3>${esc(cur.nombre)}</h3><p class="muted">${inline(cur.cuando)}</p><ol>${cur.agenda.map((a) => `<li><strong>${a.min} min</strong> · ${inline(a.t)}</li>`).join('')}</ol>${md(cur.guion)}</div>
      <h2>⏱️ Cronómetro</h2><div class="card row"><div class="timer" id="tmr" aria-live="off">${fmt(tm.left || cur.min * 60)}</div><span class="sp"></span><button class="btn primary" data-act="tstart" data-m="${cur.min}" type="button">▶ Iniciar</button><button class="btn" data-act="tstop" type="button">⏸ Pausar</button><button class="btn" data-act="treset" data-m="${cur.min}" type="button">↺ Reiniciar</button></div>
      <h2>🎲 Armar guion de reunión</h2>${genForm()}<div id="gen"></div>`;
  }
  const fmt = (s) => two(Math.floor(s / 60)) + ':' + two(s % 60);
  function genForm() {
    const projs = Object.keys(D.proyectos).sort();
    return `<div class="card"><div class="row"><label>Misión <select class="inp" id="g-p" style="width:auto">${projs.map((k) => `<option value="${k}">${k === 'sala' ? 'Sala de máquinas' : 'Misión ' + k.slice(1)}</option>`).join('')}</select></label><label>Preguntas generales <input class="inp" id="g-n" type="number" min="0" max="8" value="3" style="width:80px"></label><label>Específicas <input class="inp" id="g-m" type="number" min="0" max="8" value="3" style="width:80px"></label><button class="btn primary" data-act="gen" type="button">Sortear</button></div>
      <p class="muted">Elige áreas (vacío = todas):</p><div class="chips" id="g-areas">${AREAS.map((a) => `<label class="chip"><input type="checkbox" value="${esc(a)}" style="width:16px;height:16px"> ${esc(a)}</label>`).join('')}</div></div>`;
  }
  function pick(arr, n) { const c = arr.slice().sort(() => Math.random() - 0.5); return c.slice(0, n); }
  function gen() {
    const pid = document.getElementById('g-p').value, n = +document.getElementById('g-n').value, m = +document.getElementById('g-m').value;
    const areas = Array.from(document.querySelectorAll('#g-areas input:checked')).map((i) => i.value);
    const P = D.proyectos[pid].evaluador, num = pid === 'sala' ? 0 : parseInt(pid.slice(1), 10);
    let pool = D.banco.filter((q) => !areas.length || areas.indexOf(q.area) >= 0);
    const fresh = pool.filter((q) => !E.get('asked.' + q.id, null));
    pool = fresh.length >= n ? fresh : pool;
    const gq = pick(pool, n), sq = pick(P.preguntas || [], m), card = pick(D.programa.cartas, 1)[0], tc = pick(P.cartas || [], 1)[0];
    const html = `<div class="callout info"><div class="ch">Guion sorteado · ${esc(meta(num) ? meta(num).titulo : '')}</div><p class="muted">Empieza por una pregunta específica del proyecto y termina con la carta. Haz silencio 10 s antes de intervenir.</p></div>
      <h3>Específicas del proyecto</h3>${sq.map(qCard).join('') || '<p class="muted">Sin preguntas específicas.</p>'}
      <h3>Generales por área</h3>${gq.map(qCard).join('') || '<p class="muted">Sin preguntas.</p>'}
      <h3>Carta de restricción</h3><div class="card draw"><strong>${esc(card.t)}</strong><p>${inline(card.d)}</p><small>Busca: ${inline(card.buscar)}</small></div>
      ${tc ? `<h3>Carta de transferencia del proyecto</h3><div class="card draw"><strong>${esc(tc.titulo)}</strong><p>${inline(tc.giro)}</p><p><strong>${inline(tc.pregunta)}</strong></p><small>Busca: ${inline(tc.buscar)}</small></div>` : ''}`;
    document.getElementById('gen').innerHTML = html;
  }

  function renderBanco() {
    const f = E.get('f', { area: '', tipo: '', q: '', nuevas: false });
    const list = D.banco.filter((q) => (!f.area || q.area === f.area) && (!f.tipo || q.tipo === f.tipo) && (!f.nuevas || !E.get('asked.' + q.id, null)) && (!f.q || (q.id + ' ' + (q.en || '') + ' ' + q.es + ' ' + q.intencion).toLowerCase().indexOf(f.q.toLowerCase()) >= 0));
    return `${banner()}<h1>❓ Banco de preguntas generales</h1><p class="lead">Preguntas abiertas de nivel mid-level, por área. Las específicas de cada misión están en su paquete.</p>${langBar()}
      <div class="row" style="margin:12px 0"><select class="inp" id="f-area" style="width:auto"><option value="">Todas las áreas</option>${AREAS.map((a) => `<option${f.area === a ? ' selected' : ''}>${esc(a)}</option>`).join('')}</select><select class="inp" id="f-tipo" style="width:auto"><option value="">Todos los tipos</option>${Object.keys(TIPOS_Q).map((k) => `<option value="${k}"${f.tipo === k ? ' selected' : ''}>${TIPOS_Q[k]}</option>`).join('')}</select><input class="inp" id="f-q" type="search" placeholder="Buscar…" value="${esc(f.q)}" style="max-width:260px"><label class="chip"><input type="checkbox" id="f-new"${f.nuevas ? ' checked' : ''} style="width:16px;height:16px"> solo no preguntadas</label><span class="muted">${list.length} de ${D.banco.length}</span></div>
      <div id="qlist">${list.map(qCard).join('')}</div>`;
  }

  function renderCartas() {
    return `${banner()}<h1>🃏 Cartas de restricción</h1><p class="lead">Cambia una variable del diseño del estudiante y mira cómo rediseña. Úsalas en la reunión de diseño y en el oral de cierre.</p>
      <div class="row"><button class="btn primary" data-act="draw" type="button">🎲 Sortear una carta</button></div><div id="drawn" style="margin-top:12px"></div>
      <div class="grid g2" style="margin-top:14px">${D.programa.cartas.map((c) => `<div class="card"><strong>${esc(c.t)}</strong><p>${inline(c.d)}</p><small>Busca: ${inline(c.buscar)}</small></div>`).join('')}</div>`;
  }
  function renderExamenes() {
    return `${banner()}<h1>📝 Exámenes de temporada</h1>${md(D.programa.examenes.intro)}<div class="grid g2">${D.programa.examenes.partes.map((p) => `<div class="card"><h3>${esc(p.t)} · ${p.min} min</h3>${md(p.d)}</div>`).join('')}</div>${md(D.programa.examenes.nota)}`;
  }

  function pageLibro() {
    const rows = D.mapa.filter((p) => p.n >= 1);
    return `${banner()}<h1>📒 Libro de calificaciones</h1>
      <div class="card"><label class="fld"><span>Nombre del estudiante</span><input class="inp" id="stu" type="text" value="${esc(E.get('student', ''))}" style="max-width:360px"></label>
      <div class="row"><button class="btn primary" data-act="exp-res" type="button">📤 Exportar resultados para el estudiante</button><button class="btn" data-act="exp-all" type="button">💾 Copia de seguridad del libro</button><button class="btn" data-act="imp-all" type="button">📥 Restaurar copia</button></div><p class="muted">El archivo de resultados no incluye preguntas ni claves: solo notas, insignias y retroalimentación. El estudiante lo importa en su HTML.</p></div>
      <div class="tblwrap" style="margin-top:14px"><table class="tbl"><thead><tr><th>Misión</th><th>Pipeline /50</th><th>Comprensión /50</th><th>Total</th><th>Estado</th><th>Insignias</th></tr></thead><tbody>${[{ n: 0, titulo: 'Sala de máquinas' }].concat(rows).map((m) => { const c = pack(m.n) ? calc(m.n) : null; return `<tr><td><a href="#/p/${m.n}">${two(m.n)} · ${esc(m.titulo)}</a></td>${c && c.rated ? `<td>${c.pipe}</td><td>${c.comp}</td><td><strong>${c.total}</strong></td><td><span class="pass ${c.pass ? 'ok' : 'no'}">${c.pass ? 'Aprobada' : 'Repetir'}</span></td><td>${badges(m.n).map((b) => `<span class="chip">${esc(b)}</span>`).join(' ')}</td>` : `<td colspan="5" class="muted">${pack(m.n) ? 'Sin calificar' : 'Paquete en construcción'}</td>`}</tr>`; }).join('')}</tbody></table></div>`;
  }

  function renderPack(n) {
    const m = n === 0 ? { n: 0, titulo: 'Sala de máquinas', sub: 'Preparación del entorno', temporada: 0, modalidad: [], tipo: 'ops' } : meta(n);
    if (!m) return '<h1>No encontrado</h1>';
    const p = pack(n);
    const head = `${banner()}<header class="proj-h" style="--sc:${m.temporada ? sc(m.temporada) : 'var(--ink-2)'}"><div class="eyebrow">${n ? 'Temporada ' + m.temporada + ' · Misión ' + two(n) : 'Preparación'}</div><h1>${esc(m.titulo)}</h1><p class="sub">${esc(m.sub)}</p><div class="chips">${modChips(m)}</div></header>`;
    if (!p) {
      return head + `<div class="callout warn"><div class="ch">🚧 Paquete de evaluación en construcción</div><p>Se genera junto con la guía del estudiante. Lo definido hasta ahora:</p></div><div class="grid g2"><div class="card"><h3>Conceptos a evaluar</h3><ul>${(m.conceptos || []).map((x) => '<li>' + inline(x) + '</li>').join('')}</ul></div><div class="card"><h3>Punto de decisión</h3><p><strong>${esc(m.decision.titulo)}</strong></p><ul>${m.decision.opciones.map((x) => '<li>' + inline(x) + '</li>').join('')}</ul></div></div>`;
    }
    const id = pk(n), g = E.get('g.' + id, {}) || {}, c = calc(n);
    let h = head + `<div class="callout info"><div class="ch">Resumen para el evaluador</div>${md(p.resumen)}</div>`;
    h += `<h2>🏅 Conceptos núcleo (insignias)</h2><p class="muted">Para aprobar, todos deben quedar en nivel 3 o 4.</p><div class="tblwrap"><table class="tbl"><thead><tr><th>Concepto</th><th>Insignia</th><th>Nivel logrado</th></tr></thead><tbody>${p.conceptos_nucleo.map((k) => `<tr><td><a class="term" data-term="${esc(k.k)}" href="#/glosario/x">${esc(k.nombre)}</a></td><td>${esc(k.insignia)}</td><td><select class="inp" data-g="core.${esc(k.k)}" style="width:auto"><option value="">—</option>${[1, 2, 3, 4].map((x) => `<option value="${x}"${(g.core || {})[k.k] == x ? ' selected' : ''}>${x}</option>`).join('')}</select></td></tr>`).join('')}</tbody></table></div>`;
    h += `<h2>✅ Checklist del pipeline (50 pts)</h2><div class="tblwrap"><table class="tbl"><thead><tr><th>Qué verificar</th><th>Cómo verificarlo</th><th>Banderas rojas</th><th>Pts</th></tr></thead><tbody>${p.checklist.map((x) => `<tr><td><strong>${inline(x.item)}</strong></td><td>${inline(x.verificar)}</td><td>${inline(x.rojas)}</td><td style="min-width:90px"><input class="inp" type="number" min="0" max="${x.pts}" step="0.5" data-g="pipe.${x.id}" value="${esc((g.pipe || {})[x.id] ?? '')}" placeholder="0–${x.pts}"></td></tr>`).join('')}</tbody></table></div>`;
    h += `<h2>🗣️ Comprensión (50 pts)</h2><p class="muted">Califica después de la reunión, con evidencia de lo que dijo el estudiante.</p><div class="tblwrap"><table class="tbl"><thead><tr><th>Criterio</th><th>Nivel</th><th>Evidencia / nota</th></tr></thead><tbody>${CRIT.map((k) => `<tr><td><strong>${esc(k.nombre)}</strong><br><small>${inline(k.guia)}</small></td><td><select class="inp" data-g="crit.${k.id}" style="width:auto"><option value="">—</option>${[1, 2, 3, 4].map((x) => `<option value="${x}"${(g.crit || {})[k.id] == x ? ' selected' : ''}>${x}</option>`).join('')}</select></td><td><input class="inp" type="text" data-g="ev.${k.id}" value="${esc((g.ev || {})[k.id] || '')}" placeholder="“…” (cita sus palabras)"></td></tr>`).join('')}</tbody></table></div>`;
    h += `<div class="card" id="res" style="margin-top:14px">${resultHtml(n)}</div>`;
    h += `<h2>❓ Preguntas específicas de la misión</h2>${langBar()}<div id="plist">${(p.preguntas || []).map(qCard).join('')}</div>`;
    h += `<h2>🃏 Cartas de transferencia</h2><div class="grid g2">${(p.cartas || []).map((x) => `<div class="card"><strong>${esc(x.titulo)}</strong><p>${inline(x.giro)}</p><p><strong>${inline(x.pregunta)}</strong></p><small>Busca: ${inline(x.buscar)}</small></div>`).join('')}</div>`;
    h += `<h2>🔑 Clave de respuestas</h2>${(p.clave || []).map((s) => `<div class="card" style="margin:10px 0"><h3>${esc(s.titulo)}</h3>${md(s.md)}</div>`).join('')}`;
    h += `<h2>🧩 Soluciones válidas (no hay una sola)</h2><div class="grid g2">${(p.soluciones || []).map((s) => `<div class="card"><strong>${esc(s.titulo)}</strong>${md(s.d)}</div>`).join('')}</div>`;
    h += `<h2>💻 Código de referencia</h2><p class="muted">Para contrastar, no para entregar. Cualquier implementación equivalente es válida.</p>${(p.referencia || []).map((r) => H.codeBlock(r.code, r.lang, r.archivo)).join('')}`;
    h += `<h2>🧠 Notas para conducir la reunión</h2><ul>${(p.pistas || []).map((x) => '<li>' + inline(x) + '</li>').join('')}</ul>`;
    h += `<h2>📝 Notas privadas</h2><textarea class="ta" data-g="notes" placeholder="Observaciones…">${esc(g.notes || '')}</textarea>`;
    return h;
  }
  function resultHtml(n) {
    const c = calc(n), g = E.get('g.' + pk(n), {}) || {};
    return `<div class="score"><div class="stat"><span class="big-n">${c.total}</span><span class="muted">de 100</span></div><div class="stat"><span class="big-n" style="font-size:1.5rem">${c.pipe}/50</span><span class="muted">pipeline</span></div><div class="stat"><span class="big-n" style="font-size:1.5rem">${c.comp}/50</span><span class="muted">comprensión</span></div><div><span class="pass ${c.rated ? (c.pass ? 'ok' : 'no') : 'na'}">${c.rated ? (c.pass ? 'Aprobada' : 'Para repetir') : 'Sin calificar'}</span><br><small>${c.total >= 70 ? 'Puntaje ≥ 70' : 'Puntaje < 70'} · ${c.core.every((x) => x.l >= 3) ? 'núcleo ≥ 3' : 'algún concepto núcleo < 3 o sin calificar'}</small></div></div>
      <label class="fld"><span>Retroalimentación para el estudiante</span><textarea class="ta" data-g="fb" id="fb">${esc(g.fb || '')}</textarea></label><div class="row"><button class="btn" data-act="mkfb" data-n="${n}" type="button">✨ Generar borrador</button><button class="btn" data-act="cpfb" type="button">📋 Copiar</button></div>`;
  }
  function draftFeedback(n) {
    const c = calc(n), g = E.get('g.' + pk(n), {}) || {}, p = pack(n);
    const fuertes = CRIT.filter((k) => (g.crit || {})[k.id] >= 3).map((k) => k.nombre), brechas = CRIT.filter((k) => (g.crit || {})[k.id] && g.crit[k.id] <= 2).map((k) => k.nombre);
    const bajos = c.core.filter((x) => x.l && x.l < 3).map((x) => x.nombre), altos = c.core.filter((x) => x.l >= 3).map((x) => x.nombre);
    return `Resultado: ${c.total}/100 (pipeline ${c.pipe}/50 · comprensión ${c.comp}/50). ${c.pass ? 'Aprobada.' : 'Para repetir con una carta nueva.'}\n` +
      (altos.length ? `Dominas: ${altos.join(', ')}.\n` : '') + (fuertes.length ? `Fortalezas al explicar: ${fuertes.join(', ')}.\n` : '') +
      (bajos.length ? `Refuerza: ${bajos.join(', ')}.\n` : '') + (brechas.length ? `Mejora al explicar: ${brechas.join(', ')} (compara alternativas y usa números tuyos).\n` : '') +
      'Siguiente paso: practica en voz alta con la Brújula antes de la próxima misión.';
  }

  /* ---------- router ---------- */
  function route() {
    const parts = location.hash.replace(/^#\/?/, '').split('/').filter(Boolean), head = parts[0] || '';
    CUR = head === 'p' ? 'p/' + parts[1] : head;
    let view;
    try {
      if (head === '') view = renderHome();
      else if (head === 'politica') view = renderPolitica();
      else if (head === 'reuniones') view = renderReuniones();
      else if (head === 'banco') view = renderBanco();
      else if (head === 'cartas') view = renderCartas();
      else if (head === 'examenes') view = renderExamenes();
      else if (head === 'libro') view = pageLibro();
      else if (head === 'p') view = renderPack(parseInt(parts[1], 10));
      else if (head === 'glosario') { view = '<h1>Glosario</h1>' + (D.glosario.find((t) => t.k.toLowerCase() === decodeURIComponent(parts[1] || '').toLowerCase()) ? '' : '<p>Término no encontrado.</p>'); const t = D.glosario.find((x) => x.k.toLowerCase() === decodeURIComponent(parts[1] || '').toLowerCase()); if (t) view = `<h1>${esc(t.k)}</h1><p class="muted">${esc(t.es || '')}</p><p>${inline(t.def)}</p><p class="muted">Te lo preguntan: “${esc(t.ask || '')}”</p>`; }
      else view = '<h1>No encontrado</h1>';
    } catch (e) { console.error(e); view = '<div class="card"><h2>Ups</h2><p>' + esc(e.message) + '</p></div>'; }
    app.innerHTML = `<aside class="side" id="side">${side()}</aside><button class="burger" data-act="menu" type="button" aria-label="Menú">☰</button><main class="main" id="main">${view}</main>`;
    document.body.classList.remove('menu-open');
    window.scrollTo(0, 0);
  }
  function refreshPack(n) {
    const r = document.getElementById('res'); if (r) r.innerHTML = resultHtml(n);
    const s = document.getElementById('side'); if (s) s.innerHTML = side();
  }

  /* ---------- eventos ---------- */
  let tint = null;
  function tick() { if (tm.left <= 0) { clearInterval(tint); tint = null; H.toast('⏰ Tiempo cumplido'); return; } tm.left--; const el = document.getElementById('tmr'); if (el) el.textContent = fmt(tm.left); }
  function curPackN() { return CUR.indexOf('p/') === 0 ? parseInt(CUR.slice(2), 10) : null; }

  app.addEventListener('click', (e) => {
    const t = e.target.closest('[data-act]'); if (!t) return;
    const a = t.dataset.act;
    if (a === 'theme') { const c = E.get('theme', 'auto'), nx = c === 'auto' ? 'dark' : c === 'dark' ? 'light' : 'auto'; E.set('theme', nx); H.applyTheme(nx); }
    else if (a === 'menu') document.body.classList.toggle('menu-open');
    else if (a === 'lang') { E.set('lang', t.dataset.v); route(); }
    else if (a === 'tab') { E.set('tabReu', t.dataset.v); tm = { left: 0 }; route(); }
    else if (a === 'tstart') { if (!tm.left) tm.left = +t.dataset.m * 60; if (!tint) tint = setInterval(tick, 1000); }
    else if (a === 'tstop') { clearInterval(tint); tint = null; }
    else if (a === 'treset') { clearInterval(tint); tint = null; tm.left = +t.dataset.m * 60; const el = document.getElementById('tmr'); if (el) el.textContent = fmt(tm.left); }
    else if (a === 'gen') gen();
    else if (a === 'draw') { const c = D.programa.cartas[Math.floor(Math.random() * D.programa.cartas.length)]; document.getElementById('drawn').innerHTML = `<div class="card draw"><strong>${esc(c.t)}</strong><p>${inline(c.d)}</p><small>Busca: ${inline(c.buscar)}</small></div>`; }
    else if (a === 'ask') { const q = findQ(t.dataset.q), l = +t.dataset.l, cur = E.get('asked.' + t.dataset.q, null); E.set('asked.' + t.dataset.q, cur && cur.l === l ? null : { l: l, d: H.today() }); const card = document.getElementById('q-' + t.dataset.q); if (card && q) { const tmp = document.createElement('div'); tmp.innerHTML = qCard(q); const open = card.querySelector('details').open; card.replaceWith(tmp.firstElementChild); if (open) document.querySelector('#q-' + t.dataset.q + ' details').open = true; } }
    else if (a === 'mkfb') { const n = +t.dataset.n; E.set('g.' + pk(n) + '.fb', draftFeedback(n)); document.getElementById('fb').value = draftFeedback(n); }
    else if (a === 'cpfb') H.copyText(document.getElementById('fb').value).then(() => H.toast('Copiado'));
    else if (a === 'exp-all') H.download('de-lab-libro.json', JSON.stringify(E.all(), null, 2));
    else if (a === 'imp-all') H.pickFile((txt) => { try { const o = JSON.parse(txt); if (!o || typeof o !== 'object') throw 0; if (confirm('Esto reemplaza el libro actual. ¿Continuar?')) { E.replace(o); route(); } } catch (_) { H.toast('Archivo no válido'); } });
    else if (a === 'exp-res') {
      const out = { tipo: 'delab-resultados', version: 1, estudiante: E.get('student', ''), generado: H.today(), proyectos: {} };
      Object.keys(D.proyectos).forEach((k) => { const n = k === 'sala' ? 0 : parseInt(k.slice(1), 10), c = calc(n); if (!c || !c.rated) return; out.proyectos[k] = { total: c.total, pipeline: c.pipe, comprension: c.comp, aprobado: c.pass, insignias: badges(n), feedback: E.get('g.' + k + '.fb', ''), fecha: H.today() }; });
      H.download('de-lab-resultados.json', JSON.stringify(out, null, 2));
    }
  });
  app.addEventListener('change', (e) => {
    const t = e.target;
    if (t.dataset.g !== undefined) { const n = curPackN(); if (n === null) return; E.set('g.' + pk(n) + '.' + t.dataset.g, t.value); refreshPack(n); }
    else if (t.id === 'f-area' || t.id === 'f-tipo' || t.id === 'f-new') { const f = E.get('f', {}); f.area = document.getElementById('f-area').value; f.tipo = document.getElementById('f-tipo').value; f.nuevas = document.getElementById('f-new').checked; E.set('f', f); route(); }
  });
  app.addEventListener('input', (e) => {
    const t = e.target;
    if (t.dataset.g !== undefined && (t.tagName === 'TEXTAREA' || t.type === 'text')) { const n = curPackN(); if (n !== null) E.set('g.' + pk(n) + '.' + t.dataset.g, t.value); }
    else if (t.dataset.g !== undefined && t.type === 'number') { const n = curPackN(); if (n !== null) { E.set('g.' + pk(n) + '.' + t.dataset.g, t.value); refreshPack(n); } }
    else if (t.id === 'stu') E.set('student', t.value);
    else if (t.id === 'f-q') { const f = E.get('f', {}); f.q = t.value; E.set('f', f); const pos = t.selectionStart; route(); const el = document.getElementById('f-q'); if (el) { el.focus(); el.setSelectionRange(pos, pos); } }
  });
  window.addEventListener('hashchange', route);
  route();
})();
