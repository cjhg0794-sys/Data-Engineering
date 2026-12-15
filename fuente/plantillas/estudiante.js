/* DE Lab · app del estudiante (vanilla JS, offline) */
(function () {
  'use strict';
  const D = JSON.parse(document.getElementById('data').textContent);
  const H = window.DE, esc = H.esc, md = H.md, inline = H.inline;
  H.setGlossary(D.glosario);
  H.setLugares(D.programa.lugares);
  const S = H.makeStore('student.v1');
  H.applyTheme(S.get('theme', 'auto'));
  const app = document.getElementById('app');
  const MOD = D.programa.modalidades, TIPO = D.programa.tipos;
  let CUR = '';

  const two = (n) => (n < 10 ? '0' : '') + n;
  const pk = (n) => (n === 0 ? 'sala' : 'p' + two(n));
  const meta = (n) => D.mapa.find((p) => p.n === n);
  const pack = (n) => { const x = D.proyectos[pk(n)]; return x ? x.estudiante : null; };
  const tk = (t) => String(t).replace(/[.\s]/g, '_');
  const sc = (t) => 'var(--s' + (t || 1) + ')';
  const slug = (s) => String(s).toLowerCase().replace(/[^a-z0-9]+/g, '-');
  const chk = (path) => (S.get(path, false) ? ' checked' : '');
  const STLBL = { done: 'Completada', wip: 'En curso', todo: 'Por empezar', soon: 'Vista previa' };

  /* ---------- estado ---------- */
  function stats(n) {
    const P = pack(n); if (!P) return null;
    const ms = P.misiones, td = P.cierre.teardown || [];
    return {
      total: ms.length, done: ms.filter((m) => S.get('m.' + pk(n) + '.' + m.id, false)).length,
      tdTotal: td.length, tdDone: td.filter((_, i) => S.get('td.' + pk(n) + '.' + i, false)).length
    };
  }
  function status(n) {
    const s = stats(n); if (!s) return 'soon';
    if (s.total && s.done === s.total && s.tdDone === s.tdTotal) return 'done';
    return (s.done > 0 || s.tdDone > 0) ? 'wip' : 'todo';
  }
  const modChips = (m) => (m.modalidad || []).map((id) => MOD[id] ? `<span class="chip" title="${esc(MOD[id].descr)}">${MOD[id].icono} ${esc(MOD[id].nombre)}</span>` : '').join('');

  /* ---------- barra lateral ---------- */
  const nl = (href, ico, txt, on) => `<a href="${href}" class="${on ? 'on' : ''}"><span>${ico}</span><span>${txt}</span></a>`;
  function side() {
    let h = '<div class="brand"><div class="logo">🧭</div><div><strong>DE Lab</strong><small>Guía del estudiante</small></div></div><nav class="nav">';
    h += nl('#/', '🏠', 'Inicio', CUR === '') + nl('#/empezar', '📋', 'Antes de empezar', CUR === 'empezar') + nl('#/sala', '🛠️', 'Sala de máquinas', CUR === 'sala');
    D.programa.temporadas.forEach((t) => {
      h += `<div class="navsec" style="--sc:${sc(t.n)}"><span class="sdot"></span>T${t.n} · ${esc(t.nombre)}</div>`;
      D.mapa.filter((p) => p.temporada === t.n).forEach((p) => {
        const st = status(p.n);
        h += `<a href="#/p/${p.n}" class="${CUR === 'p/' + p.n ? 'on' : ''}" style="--sc:${sc(t.n)}"><span class="pdot st-${st}" title="${STLBL[st]}">${st === 'done' ? '✓' : ''}</span><span>${two(p.n)} · ${esc(p.titulo)}${p.jefe ? ' ⭐' : ''}</span></a>`;
      });
    });
    h += '<div class="navsec"><span>Herramientas</span></div>' +
      nl('#/stack', '🧰', 'Servicios por misión', CUR === 'stack') + nl('#/datos', '📦', 'Datos y descargas', CUR === 'datos') +
      nl('#/brujula', '🧭', 'Brújula de preguntas', CUR === 'brujula') + nl('#/cli', '⌨️', 'CLI básico', CUR === 'cli') +
      nl('#/glosario', '📖', 'Glosario', CUR.indexOf('glosario') === 0) + nl('#/patrones', '🃏', 'Patrones', CUR === 'patrones') +
      nl('#/cementerio', '🪦', 'Cementerio', CUR === 'cementerio') + nl('#/repaso', '🔁', 'Repaso', CUR === 'repaso') +
      nl('#/costos', '💸', 'Costos y teardown', CUR === 'costos') + nl('#/progreso', '📈', 'Mi progreso', CUR === 'progreso');
    return h + '</nav><div class="side-f"><button class="btn sm" data-act="theme" type="button">🌓 Tema</button></div>';
  }

  /* ---------- páginas ---------- */
  function renderHome() {
    const total = D.mapa.filter((p) => p.n >= 1);
    const done = total.filter((p) => status(p.n) === 'done').length;
    const ready = total.filter((p) => pack(p.n)).length;
    let h = `<section class="hero"><div class="eyebrow">Programa 100 % práctico · meta: nivel mid-level</div>
      <h1>De cero a Data Engineer en 25 pipelines</h1>
      <p class="lead">${esc(D.programa.lema)}</p>
      <div class="chips">${D.programa.stack.map((s) => `<span class="chip">${esc(s)}</span>`).join('')}</div>
      <div class="cta"><a class="btn primary" href="#/empezar">📋 Antes de empezar</a><a class="btn" href="#/sala">🛠️ Sala de máquinas</a><a class="btn" href="#/p/1">🚕 Misión 01</a></div>
      <p class="muted">${done} de 25 misiones completadas · ${ready} con guía paso a paso (las demás tienen vista previa y se publican por temporada). Sigue el orden si quieres, pero puedes abrir cualquier misión cuando quieras: lo que cuenta es completarlas.</p></section>`;
    h += '<h2>Cómo funciona cada misión</h2><div class="grid g3">' + D.programa.como.map((c) => `<div class="card how"><div class="big">${c.i}</div><strong>${esc(c.t)}</strong><span class="muted">${inline(c.d)}</span></div>`).join('') + '</div>';
    if (D.programa.datos) h += '<h2>De dónde salen los datos</h2><p class="muted">' + inline(D.programa.datos.lead) + '</p><div class="grid g3">' + D.programa.datos.items.map((c) => `<div class="card how"><div class="big">${c.i}</div><strong>${esc(c.t)}</strong><span class="muted">${inline(c.d)}</span></div>`).join('') + '</div>';
    h += '<h2>El mapa</h2>';
    D.programa.temporadas.forEach((t) => {
      const ps = D.mapa.filter((p) => p.temporada === t.n);
      h += `<section class="season" style="--sc:${sc(t.n)}"><div class="season-h"><h3>Temporada ${t.n} · ${esc(t.nombre)}</h3>${H.segBar(ps.map((p) => ({ state: status(p.n) === 'todo' ? 'todo' : status(p.n), label: p.titulo })), 'Progreso de la temporada ' + t.n, sc(t.n))}</div><p class="muted">${esc(t.lema)}</p><div class="pcards">`;
      ps.forEach((p) => {
        const st = status(p.n);
        h += `<a class="pcard ${st === 'soon' ? 'soon' : ''}" href="#/p/${p.n}" style="--sc:${sc(t.n)}"><span class="pn"><span>MISIÓN ${two(p.n)}${p.jefe ? ' · ⭐ JEFE' : ''}</span><span>${STLBL[st]}</span></span><strong>${esc(p.titulo)}</strong><span class="psub">${esc(p.sub)}</span><span class="pstack">🧰 ${p.stack.slice(0, 6).map(esc).join(' · ')}</span><span class="chips">${modChips(p)}<span class="chip">${esc(TIPO[p.tipo] || p.tipo)}</span></span></a>`;
      });
      h += '</div></section>';
    });
    h += '<h2>Reglas de oro</h2><div class="grid g2">' + D.programa.reglas.map((r) => `<div class="card"><strong>${r.i} ${esc(r.t)}</strong><p class="muted">${inline(r.d)}</p></div>`).join('') + '</div>';
    return h;
  }

  function projHeader(m, P) {
    const t = m.temporada || 0, color = t ? sc(t) : 'var(--ink-2)', s = P ? stats(m.n) : null;
    const res = S.get('eval.proyectos.' + pk(m.n), null);
    return `<header class="proj-h" style="--sc:${color}"><div class="eyebrow">${m.n ? `Temporada ${t} · Misión ${two(m.n)}${m.jefe ? ' · ⭐ Jefe de temporada' : ''}` : 'Antes de empezar'}</div>
      <h1>${esc(m.titulo)}</h1><p class="sub">${esc(m.sub)}</p>
      <div class="chips">${modChips(m)}<span class="chip">${esc(TIPO[m.tipo] || m.tipo || '')}</span><span class="chip">⏱ ${esc(m.tiempo)}</span><span class="chip">💸 ${esc(m.costo)}</span>${P ? `<span class="chip">🔎 Revisión: ${esc(P.meta.verificado)}</span>` : ''}</div>
      ${s ? `<div class="row" style="margin-top:14px"><div class="meter sp" aria-hidden="true"><i data-bar="${m.n}" style="width:${s.total ? Math.round(100 * s.done / s.total) : 0}%"></i></div><small data-prog="${m.n}">${s.done}/${s.total} misiones · teardown ${s.tdDone}/${s.tdTotal}</small></div>` : ''}
      ${res ? `<div class="callout ${res.aprobado ? 'ok' : 'warn'}" style="margin-bottom:0"><div class="ch">${res.aprobado ? '✅ Aprobada' : '🔁 Para repetir'} · ${res.total}/100 <small>(pipeline ${res.pipeline}/50 · comprensión ${res.comprension}/50)</small></div>${(res.insignias || []).map((b) => `<span class="chip">${esc(b)}</span>`).join(' ')}${res.feedback ? '<p>' + inline(res.feedback).replace(/\n/g, '<br>') + '</p>' : ''}</div>` : ''}
    </header>`;
  }

  const SECS = [['s-ticket', '🎫 Ticket'], ['s-aprender', '🎯 Aprender'], ['s-radar', '📡 Radar'], ['s-arq', '🗺️ Arquitectura'], ['s-misiones', '🚀 Misiones'], ['s-decision', '🧭 Decisión'], ['s-cierre', '🧹 Cierre']];
  const secnav = (P) => '<nav class="secnav" aria-label="Secciones">' + SECS.filter((s) => s[0] !== 's-decision' || P.decision).map((s) => `<button class="btn sm" type="button" data-act="scroll" data-to="${s[0]}">${s[1]}</button>`).join('') + '</nav>';

  function block(b) {
    switch (b.t) {
      case 'txt': return '<div>' + md(b.md) + '</div>';
      case 'consola': return `<div class="consola${b.donde ? ' lg-' + esc(b.donde) : ''}"><div class="ch">${H.lugarPill(b.donde)}<span>${esc(b.titulo || 'Pasos')}</span></div><ol>${b.pasos.map((p) => '<li>' + inline(p) + '</li>').join('')}</ol></div>`;
      case 'code': return H.codeBlock(b.code, b.lang, b.titulo, b.donde);
      case 'tarea': return `<div class="callout tarea"><div class="ch">✍️ Tu turno</div>${md(b.md)}${b.code ? H.codeBlock(b.code, b.lang || 'python', b.titulo || 'esqueleto', b.donde) : ''}</div>`;
      case 'tabla': return `<div class="tblwrap"><table class="tbl"><thead><tr>${b.cols.map((c) => '<th>' + esc(c) + '</th>').join('')}</tr></thead><tbody>${b.filas.map((r) => '<tr>' + r.map((c) => '<td>' + (String(c).indexOf('@lugar:') === 0 ? H.lugarPill(String(c).slice(7)) : inline(c)) + '</td>').join('') + '</tr>').join('')}</tbody></table></div>`;
      case 'enlaces': return `<div class="row" style="margin:10px 0">${b.items.map((it) => `<a class="btn" href="${esc(it[0])}">${esc(it[1])}</a>`).join('')}</div>`;
      case 'check': return `<div class="callout check"><div class="ch">✅ Deberías ver</div>${md(b.md)}</div>`;
      case 'ask': return `<div class="callout ask"><div class="ch">💭 Pregúntate</div>${md(b.md)}</div>`;
      case 'cost': return `<div class="callout cost"><div class="ch">💸 Ojo con el costo</div>${md(b.md)}</div>`;
      case 'warn': return `<div class="callout warn"><div class="ch">⚠️ Cuidado</div>${md(b.md)}</div>`;
      case 'nota': return `<div class="callout info"><div class="ch">ℹ️ ${esc(b.titulo || 'Nota')}</div>${md(b.md)}</div>`;
      case 'hint': return b.niveles.map((x, i) => `<details class="hint"><summary>💡 Pista ${i + 1} · ${['dirección', 'pieza clave', 'casi la solución'][i] || ''}</summary><div>${md(x)}</div></details>`).join('');
      default: return '';
    }
  }
  function missions(n, P) {
    let out = '', last = null;
    P.misiones.forEach((m, i) => {
      if (m.fase !== last) { out += `<div class="phase">${esc(m.fase)}</div>`; last = m.fase; }
      const path = 'm.' + pk(n) + '.' + m.id, d = S.get(path, false);
      out += `<div class="step${d ? ' done' : ''}" id="${pk(n)}-${m.id}"><div class="step-h"><input type="checkbox" data-path="${path}" data-step="1" aria-label="Marcar como hecha"${d ? ' checked' : ''}><h3><span class="num">${i + 1}</span>${inline(m.titulo)}</h3><span class="t">⏱ ${esc(m.tiempo || '')}</span></div><div class="step-b">${m.bloques.map(block).join('')}</div></div>`;
    });
    return out;
  }
  const area = (path, label, ph) => `<label class="fld"><span>${label}</span><textarea class="ta" data-path="${path}" placeholder="${esc(ph || '')}">${esc(S.get(path, ''))}</textarea></label>`;

  function radar(n, P) {
    return '<div class="radar">' + P.radar.map((k) => {
      const t = H.getTerm(k), key = tk(k), base = 'rd.' + pk(n) + '.' + key;
      return `<div class="rchip"><div>${t ? `<a class="term" data-term="${esc(t.k)}" href="#/glosario/${encodeURIComponent(t.k)}">${esc(t.k)}</a> <small>· ${esc(t.es || '')}</small>` : esc(k)}</div><div class="tl"><label><input type="checkbox" data-path="${base}.u"${chk(base + '.u')}> lo usé</label><label><input type="checkbox" data-path="${base}.e"${chk(base + '.e')}> lo explico</label></div></div>`;
    }).join('') + '</div>';
  }

  function decision(n, P) {
    const d = P.decision, base = 'dec.' + pk(n);
    let h = `<h2 class="sec" id="s-decision">🧭 Punto de decisión: ${esc(d.titulo)}</h2>${md(d.contexto)}<div class="opts">`;
    h += d.opciones.map((o) => `<div class="opt"><h4>${esc(o.id)} · ${esc(o.nombre)}</h4>${md(o.desc)}<p class="pc">👍 ${inline(o.pros)}</p><p class="pc">👎 ${inline(o.contras)}</p></div>`).join('') + '</div>';
    h += `<h3>Tu ficha de trade-offs</h3><p class="muted">${inline(d.instruccion)}</p><div class="tblwrap"><table class="tbl"><thead><tr><th>Medición</th>${d.opciones.map((o) => `<th>${esc(o.id)}</th>`).join('')}</tr></thead><tbody>`;
    h += d.filas.map((f, i) => `<tr><td>${inline(f)}</td>${d.opciones.map((o) => `<td><input class="inp" type="text" data-path="${base}.c.${o.id}_${i}" value="${esc(S.get(base + '.c.' + o.id + '_' + i, ''))}"></td>`).join('')}</tr>`).join('') + '</tbody></table></div>';
    h += area(base + '.eleccion', '¿Con cuál te quedas y por qué? (usa números de tu tabla)') + area(base + '.umbral', '¿A partir de qué volumen, costo o requisito cambiarías de decisión?');
    return h;
  }

  function cierre(n, P) {
    const c = P.cierre, id = pk(n);
    let h = '<h2 class="sec" id="s-cierre">🧹 Cierre de la misión</h2>';
    h += '<h3>Qué revisará el evaluador</h3><p class="muted">Tu checklist de entrega. Márcala cuando puedas demostrar cada punto.</p><ul class="lst">' +
      c.entrega.map((x, i) => `<li><input type="checkbox" data-path="dod.${id}.${i}"${chk('dod.' + id + '.' + i)}><span>${inline(x)}</span></li>`).join('') + '</ul>';
    h += '<h3>Teardown: elimina lo que creaste</h3><div class="callout cost"><div class="ch">💸 Regla del programa</div><p>Al terminar cada pipeline se borra todo lo que cobra o pueda cobrar. Re-crearlo es parte del aprendizaje: tu código lo hace reproducible.</p></div><ul class="lst">' +
      c.teardown.map((x, i) => `<li><input type="checkbox" data-path="td.${id}.${i}" data-step="1"${chk('td.' + id + '.' + i)}><span>${inline(x.t)}${x.code ? H.codeBlock(x.code, x.lang || 'bash', x.titulo || 'terminal', x.donde) : ''}</span></li>`).join('') + '</ul>';
    h += '<h3>Retro rápida</h3>' + c.retro.map((r, i) => area('tx.' + id + '.retro' + i, esc(r))).join('');
    h += '<h3>Tu pitch de 30 segundos</h3>' + md(c.pitch.guia) + area('tx.' + id + '.pitch', 'Escríbelo aquí y dilo en voz alta', c.pitch.ejemplo);
    h += '<h3>Practica en voz alta (preguntas abiertas)</h3><p class="muted">Responde con tus palabras, en 3–5 líneas. En inglés si te animas: así suenan las entrevistas reales.</p>';
    h += c.practica.map((q, i) => `<div class="card" style="margin:10px 0"><strong>${inline(q.en)}</strong><div class="muted">${inline(q.es)}</div>${area('tx.' + id + '.q' + i, 'Tu respuesta', '')}</div>`).join('');
    h += '<h3>Prepárate para la reunión con el evaluador</h3>' + md(c.reunion);
    return h;
  }

  function renderPending(m) {
    const li = (a) => (a || []).map((x) => '<li>' + inline(x) + '</li>').join('');
    let h = '<div class="callout info"><div class="ch">👀 Vista previa</div><p>La guía paso a paso de esta misión se publica por temporada. Ya puedes ver qué vas a construir, con qué servicios y qué decisión tomarás. <strong>Puedes abrirla sin haber terminado las anteriores.</strong></p></div>';
    h += `<div class="grid g2"><div class="card c-blue"><h3>🎫 Ticket</h3>${md(m.ticket)}</div><div class="card c-teal"><h3>🧪 Datos</h3>${md(m.datos)}<p class="muted">Stack: ${m.stack.map(esc).join(' · ')}</p></div></div>`;
    h += `<div class="two" style="margin-top:14px"><div class="card c-green"><h3>🎯 Vas a aprender</h3><ul>${li(m.aprender)}</ul></div><div class="card c-orange"><h3>🏋️ Vas a practicar más</h3><ul>${li(m.practicar)}</ul></div></div>`;
    h += `<div class="card c-violet" style="margin-top:14px"><h3>🧭 Punto de decisión</h3><p><strong>${esc(m.decision.titulo)}</strong></p><ul>${li(m.decision.opciones)}</ul></div>`;
    h += `<h2>📡 Radar de vacantes (adelanto)</h2><div class="chips">${m.radar.map((k) => { const t = H.getTerm(k); return t ? `<a class="chip term" data-term="${esc(t.k)}" href="#/glosario/${encodeURIComponent(t.k)}">${esc(t.k)}</a>` : `<span class="chip">${esc(k)}</span>`; }).join('')}</div>`;
    return h;
  }

  function renderProject(n) {
    const m = meta(n); if (!m) return notFound();
    const P = pack(n);
    const wrap = (x) => `<div class="proj" style="--sc:${m.temporada ? sc(m.temporada) : 'var(--ink-2)'}">${x}</div>`;
    let h = projHeader(m, P);
    if (!P) return wrap(h + renderPending(m));
    h += secnav(P);
    h += `<section class="sec" id="s-ticket"><div class="callout ticket"><div class="ch">🎫 ${esc(P.ticket.de)}</div>${md(P.ticket.texto)}</div></section>`;
    h += `<section class="sec" id="s-aprender"><div class="two"><div class="card c-green"><h3>🎯 Vas a aprender</h3><ul>${P.aprender.map((x) => '<li>' + inline(x) + '</li>').join('')}</ul></div><div class="card c-orange"><h3>🏋️ Vas a practicar más</h3><ul>${P.practicar.map((x) => '<li>' + inline(x) + '</li>').join('')}</ul></div></div></section>`;
    h += `<section class="sec" id="s-radar"><h2>📡 Radar de vacantes</h2><p class="muted">Términos que piden las vacantes y salen en entrevistas. Toca uno para ver su definición. Marca “lo usé” cuando lo hayas aplicado y “lo explico” cuando puedas decirlo con tus palabras.</p>${radar(n, P)}</section>`;
    h += `<section class="sec" id="s-arq"><h2>🗺️ Arquitectura objetivo</h2>${H.flow(P.arquitectura)}<div class="grid g2" style="margin-top:12px"><div class="card c-teal"><h3>🧪 Datos</h3>${P.datos.map((d) => `<div class="dato"><strong>${esc(d.nombre)}</strong><br><small>${inline(d.nota)}</small>${d.url ? H.codeBlock(d.url, '', 'URL', 'url') : ''}</div>`).join('')}</div><div class="card c-slate"><h3>🔧 Versiones y requisitos</h3><dl class="kv">${P.meta.versiones.map((v) => `<dt>${esc(v[0])}</dt><dd>${inline(v[1])}</dd>`).join('')}</dl></div></div></section>`;
    h += `<section class="sec"><h2>💭 Antes de construir, pregúntate</h2><p class="muted">Preguntas abiertas: no tienen una sola respuesta. Anota las tuyas; las vas a necesitar en la reunión.</p><ul>${P.preguntate.map((x) => '<li>' + inline(x) + '</li>').join('')}</ul></section>`;
    h += `<section class="sec" id="s-misiones"><h2>🚀 Misiones</h2>${missions(n, P)}</section>`;
    if (P.decision) h += `<section>${decision(n, P)}</section>`;
    h += `<section>${cierre(n, P)}</section>`;
    return wrap(h);
  }

  function renderBrujula() {
    return `<h1>🧭 Brújula de preguntas abiertas</h1><p class="lead">Un buen ingeniero de datos no busca “la” solución: se pregunta cosas y compara caminos. Usa estas 8 direcciones en <strong>cada</strong> pipeline, antes de construir y otra vez al cerrar.</p>
      <div class="callout ask"><div class="ch">💭 La regla de las 3 alternativas</div>${md(D.programa.regla3)}</div>
      <div class="grid g2">${D.programa.brujula.map((b) => `<div class="card"><h3>${b.i} ${esc(b.t)}</h3><ul>${b.q.map((x) => '<li>' + inline(x) + '</li>').join('')}</ul></div>`).join('')}</div>`;
  }

  function renderCli() {
    return `<h1>⌨️ CLI básico</h1><p class="lead">No necesitas ser experto en terminal: con estos comandos básicos haces el 90 % de lo que pide el programa. Todo lo demás se crea en las consolas web.</p>
      <div class="callout info"><div class="ch">💻 ¿Dónde se escriben estos comandos?</div>${md(D.programa.cli_intro)}</div>
      ${D.programa.cli.map((g) => `<h2>${esc(g.grupo)}</h2><div class="grid g2">${g.cmds.map((c) => `<div class="card"><strong>${esc(c.que)}</strong>${H.codeBlock(c.cmd, 'bash', 'terminal', 'local')}${c.nota ? `<small>${inline(c.nota)}</small>` : ''}</div>`).join('')}</div>`).join('')}
      <div class="callout ask"><div class="ch">🎯 Reto</div>${md(D.programa.cli_reto)}</div>`;
  }

  function renderGlosario(sel) {
    const areas = Array.from(new Set(D.glosario.map((t) => t.area)));
    let h = `<h1>📖 Glosario</h1><p class="lead">Los términos clave están en inglés a propósito: así los reconoces en vacantes y entrevistas. Cada uno trae cómo te lo preguntan.</p>
      <div class="row"><input class="inp" id="gq" type="search" placeholder="Buscar término…" style="max-width:320px" aria-label="Buscar"><span class="chips" id="gareas">${areas.map((a) => `<button class="btn sm" type="button" data-act="garea" data-a="${esc(a)}">${esc(a)}</button>`).join('')}</span></div><div id="glist" class="grid" style="margin-top:14px">`;
    h += D.glosario.map((t) => `<article class="card gcard" id="g-${slug(t.k)}" data-a="${esc(t.area)}" data-q="${esc((t.k + ' ' + (t.es || '') + ' ' + t.def).toLowerCase())}"><div class="row"><h3 style="margin:0">${esc(t.k)}</h3><span class="muted">${esc(t.es || '')}</span><span class="sp"></span><span class="chip">${esc(t.area)}</span></div><p>${inline(t.def)}</p>${t.ask ? `<p class="muted">Te lo preguntan: “${esc(t.ask)}”</p>` : ''}</article>`).join('') + '</div>';
    return h;
  }
  function renderPatrones() {
    return `<h1>🃏 Cartas de patrón</h1><p class="lead">Retos comunes y las soluciones que usa la industria. Ninguna carta tiene “la” respuesta: lee cuándo elegir cada salida.</p><div class="grid g2">${D.patrones.map((p) => `<article class="card"><h3>${esc(p.titulo)}</h3><p><strong>Problema.</strong> ${inline(p.problema)}</p><ul>${p.salidas.map((s) => `<li><strong>${esc(s.id)})</strong> ${inline(s.t)}</li>`).join('')}</ul><p><strong>Elige…</strong> ${inline(p.elige)}</p><p>⚠️ <strong>Trampa.</strong> ${inline(p.trampa)}</p><p class="muted">Te preguntan: “${esc(p.pregunta)}”</p></article>`).join('')}</div>`;
  }
  function renderCementerio() {
    return `<h1>🪦 Cementerio de tecnologías</h1><p class="lead">No se enseña a usarlas: se enseña a reconocerlas en código viejo y a explicar por qué se abandonaron. Toca una carta.</p><div class="grid g3">${D.cementerio.map((c) => `<details class="card"><summary><strong>${esc(c.k)}</strong></summary><p><strong>Qué fue.</strong> ${inline(c.fue)}</p><p><strong>Por qué murió.</strong> ${inline(c.porque)}</p><p><strong>Hoy se usa.</strong> ${inline(c.hoy)}</p></details>`).join('')}</div>`;
  }

  /* repaso espaciado (Leitner) */
  const INTERVALS = [0, 1, 3, 7, 14, 30];
  let queue = null, cur = null, shown = false;
  function deck() {
    const cards = D.glosario.map((t) => ({ id: 't:' + tk(t.k), front: t.k, back: `<strong>${esc(t.es || '')}</strong><p>${inline(t.def)}</p>${t.ask ? `<p class="muted">Te lo preguntan: “${esc(t.ask)}”</p>` : ''}` }));
    D.patrones.forEach((p) => cards.push({ id: 'p:' + p.id, front: p.titulo + ': ¿qué opciones hay y cuándo eliges cada una?', back: `<p>${inline(p.problema)}</p><ul>${p.salidas.map((s) => `<li><strong>${esc(s.id)})</strong> ${inline(s.t)}</li>`).join('')}</ul><p><strong>Elige…</strong> ${inline(p.elige)}</p>` }));
    return cards;
  }
  function dueCards() { const t = H.today(); return deck().filter((c) => { const s = S.get('fc.' + tk(c.id), null); return !s || s.d <= t; }); }
  function fcHtml() {
    if (!cur) return `<div class="card fc"><div class="front">🎉 ¡Al día!</div><p class="muted">No tienes tarjetas pendientes. Vuelve mañana o estudia el glosario.</p></div>`;
    return `<div class="card fc"><div class="muted">Quedan ${queue.length + 1}</div><div class="front">${esc(cur.front)}</div>${shown ? `<div style="text-align:left">${cur.back}</div><div class="row" style="justify-content:center"><button class="btn" data-act="fc" data-g="0" type="button">Otra vez</button><button class="btn" data-act="fc" data-g="1" type="button">Difícil</button><button class="btn primary" data-act="fc" data-g="2" type="button">Bien</button><button class="btn" data-act="fc" data-g="3" type="button">Fácil</button></div>` : `<div><button class="btn primary" data-act="fcshow" type="button">Mostrar respuesta</button></div>`}</div>`;
  }
  function renderRepaso() {
    queue = dueCards().sort(() => Math.random() - 0.5); cur = queue.shift() || null; shown = false;
    return `<h1>🔁 Repaso espaciado</h1><p class="lead">Tarjetas del glosario y de los patrones. Primero intenta responder en voz alta; luego revisa y califica con honestidad.</p><div id="fcbox">${fcHtml()}</div>`;
  }

  function renderCostos() {
    const c = D.programa.costos;
    return `<h1>💸 Costos y teardown</h1><p class="lead">${esc(c.lead)}</p>
      <div class="callout cost"><div class="ch">💸 Plan de AWS: lee esto antes de crear tu cuenta</div>${md(c.plan_aws)}</div>
      <h2>Reglas</h2><div class="grid g2">${c.reglas.map((r) => `<div class="card"><strong>${r.i} ${esc(r.t)}</strong><p class="muted">${inline(r.d)}</p></div>`).join('')}</div>
      <h2>Lista de apagado por servicio</h2><div class="tblwrap"><table class="tbl"><thead><tr><th>Servicio</th><th>Qué cobra</th><th>Cómo lo apagas</th></tr></thead><tbody>${c.kill.map((k) => `<tr><td><strong>${esc(k.s)}</strong></td><td>${inline(k.cobra)}</td><td>${inline(k.apagar)}</td></tr>`).join('')}</tbody></table></div>
      <h2>Servicios de AWS que practicarás (y los que solo conocerás)</h2><div class="grid g2"><div class="card"><h3>Núcleo: se practican</h3><ul>${D.programa.aws_core.map((s) => `<li>${inline(s)}</li>`).join('')}</ul></div><div class="card"><h3>Solo concepto</h3><ul>${D.programa.aws_concepto.map((s) => `<li>${inline(s)}</li>`).join('')}</ul></div></div>`;
  }

  function renderProgreso() {
    const tot = D.mapa.filter((p) => p.n >= 1);
    let used = 0, expl = 0, terms = 0;
    tot.forEach((m) => { const P = pack(m.n); if (!P) return; P.radar.forEach((k) => { terms++; if (S.get('rd.' + pk(m.n) + '.' + tk(k) + '.u', false)) used++; if (S.get('rd.' + pk(m.n) + '.' + tk(k) + '.e', false)) expl++; }); });
    const done = tot.filter((p) => status(p.n) === 'done').length;
    const ev = S.get('eval', null);
    let h = `<h1>📈 Mi progreso</h1><div class="grid g3"><div class="card stat"><span class="big-n">${done}/25</span><span class="muted">misiones completadas</span></div><div class="card stat"><span class="big-n">${used}/${terms || 0}</span><span class="muted">términos del radar que ya usaste</span></div><div class="card stat"><span class="big-n">${expl}/${terms || 0}</span><span class="muted">términos que puedes explicar</span></div></div>`;
    h += '<h2>Por temporada</h2><div class="tblwrap"><table class="tbl"><thead><tr><th>Temporada</th><th>Avance</th><th>Completadas</th></tr></thead><tbody>' + D.programa.temporadas.map((t) => { const ps = tot.filter((p) => p.temporada === t.n), d = ps.filter((p) => status(p.n) === 'done').length; return `<tr><td>T${t.n} · ${esc(t.nombre)}</td><td style="min-width:180px">${H.segBar(ps.map((p) => ({ state: status(p.n), label: p.titulo })), t.nombre, sc(t.n))}</td><td>${d}/${ps.length}</td></tr>`; }).join('') + '</tbody></table></div>';
    h += '<h2>Resultados del evaluador</h2>';
    if (ev && ev.proyectos && Object.keys(ev.proyectos).length) {
      h += `<p class="muted">Importado el ${esc(ev.generado || '')}${ev.estudiante ? ' · ' + esc(ev.estudiante) : ''}</p><div class="tblwrap"><table class="tbl"><thead><tr><th>Misión</th><th>Total</th><th>Estado</th><th>Insignias</th></tr></thead><tbody>${Object.keys(ev.proyectos).sort().map((k) => { const r = ev.proyectos[k]; return `<tr><td>${esc(k)}</td><td>${r.total}/100</td><td>${r.aprobado ? '✅ Aprobada' : '🔁 Repetir'}</td><td>${(r.insignias || []).map((b) => `<span class="chip">${esc(b)}</span>`).join(' ')}</td></tr>`; }).join('')}</tbody></table></div>`;
    } else h += '<p class="muted">Aún no has importado resultados. Tu evaluador te entregará un archivo <code>de-lab-resultados.json</code>.</p>';
    h += '<div class="row" style="margin-top:12px"><button class="btn" data-act="imp-eval" type="button">📥 Importar resultados del evaluador</button></div>';
    h += '<h2>Copia de seguridad</h2><p class="muted">Tu progreso vive en este navegador. Exporta una copia para no perderlo si cambias de equipo o borras datos.</p><div class="row"><button class="btn" data-act="exp" type="button">📤 Exportar mi progreso</button><button class="btn" data-act="imp" type="button">📥 Importar progreso</button></div>';
    return h;
  }
  function renderEmpezar() {
    const E = D.programa.empezar;
    let h = `<h1>📋 ${esc(E.titulo)}</h1><p class="lead">${inline(E.lead)}</p>`;
    E.secciones.forEach((s, i) => { h += `<section class="sec esec e${i % 5}" id="e-${esc(s.id)}"><h2>${esc(s.titulo)}</h2>${s.bloques.map(block).join('')}</section>`; });
    return h;
  }
  function renderDatos() {
    let h = '<h1>📦 Datos y descargas</h1><p class="lead">' + inline('En este repositorio **no hay datos**: se descargan desde su fuente oficial. Lo que bajes queda en la carpeta `data/` de **tu** repositorio de trabajo, que el `.gitignore` de la Sala ya ignora. Aquí está de dónde sale todo.') + '</p>';
    D.mapa.forEach((m) => {
      const P = pack(m.n), fuentes = P ? (P.datos || []) : (D.programa.fuentes || []).filter((f) => f.mision === m.n);
      if (!fuentes.length) return;
      h += `<section class="card scard" style="margin:12px 0;--sc:${m.temporada ? sc(m.temporada) : 'var(--ink-2)'}"><h3><a href="#/${m.n === 0 ? 'sala' : 'p/' + m.n}">${m.n === 0 ? 'Sala de máquinas' : 'Misión ' + two(m.n) + ' · ' + esc(m.titulo)}</a>${P ? '' : ' <span class="chip">Vista previa</span>'}</h3>` +
        fuentes.map((d) => `<div class="dato"><strong>${esc(d.nombre)}</strong><br><small>${inline(d.nota || '')}</small>${d.url ? H.codeBlock(d.url, '', 'URL', 'url') : ''}</div>`).join('') + '</section>';
    });
    return h;
  }
  function renderStack() {
    let h = '<h1>🧰 Servicios por misión</h1><p class="lead">Qué herramientas usarás en cada misión, de dónde salen sus datos y qué decisión tomarás. Úsalo para ver el panorama completo o para saltar a la misión que quieras.</p>';
    h += '<div class="tblwrap"><table class="tbl tstack"><thead><tr><th>Misión</th><th>Servicios y herramientas</th><th>Datos</th><th>Decisión</th></tr></thead><tbody>' +
      D.mapa.map((m) => `<tr style="--sc:${m.temporada ? sc(m.temporada) : 'var(--ink-2)'}"><td class="tsc"><a href="#/${m.n === 0 ? 'sala' : 'p/' + m.n}"><strong>${m.n === 0 ? 'Sala' : two(m.n)}</strong> · ${esc(m.titulo)}</a></td><td><div class="chips">${m.stack.map((x) => `<span class="chip">${esc(x)}</span>`).join('')}</div></td><td>${inline(m.datos)}</td><td><strong>${esc(m.decision.titulo)}</strong><br><small>${m.decision.opciones.map(esc).join(' · ')}</small></td></tr>`).join('') + '</tbody></table></div>';
    return h;
  }
  const notFound = () => '<h1>No encontrado</h1><p><a href="#/">Volver al inicio</a></p>';

  /* ---------- router ---------- */
  function route() {
    const parts = location.hash.replace(/^#\/?/, '').split('/').filter(Boolean);
    const head = parts[0] || '';
    CUR = head === 'p' ? 'p/' + parts[1] : (head === 'glosario' && parts[1] ? 'glosario' : head);
    let view;
    try {
      if (head === '') view = renderHome();
      else if (head === 'empezar') view = renderEmpezar();
      else if (head === 'datos') view = renderDatos();
      else if (head === 'stack') view = renderStack();
      else if (head === 'sala') view = renderProject(0);
      else if (head === 'p') view = renderProject(parseInt(parts[1], 10));
      else if (head === 'brujula') view = renderBrujula();
      else if (head === 'cli') view = renderCli();
      else if (head === 'glosario') view = renderGlosario();
      else if (head === 'patrones') view = renderPatrones();
      else if (head === 'cementerio') view = renderCementerio();
      else if (head === 'repaso') view = renderRepaso();
      else if (head === 'costos') view = renderCostos();
      else if (head === 'progreso') view = renderProgreso();
      else view = notFound();
    } catch (e) { console.error(e); view = '<div class="card"><h2>Ups</h2><p>Error al dibujar la página: ' + esc(e.message) + '</p></div>'; }
    app.innerHTML = `<aside class="side" id="side">${side()}</aside><button class="burger" data-act="menu" type="button" aria-label="Menú">☰</button><main class="main" id="main">${view}</main>`;
    document.body.classList.remove('menu-open');
    window.scrollTo(0, 0);
    if (head === 'glosario' && parts[1]) {
      const el = document.getElementById('g-' + slug(decodeURIComponent(parts[1])));
      if (el) { el.classList.add('flash'); el.scrollIntoView({ block: 'center' }); }
    }
  }

  function refresh() {
    const side = document.getElementById('side'); if (side) side.innerHTML = side_();
    document.querySelectorAll('[data-prog]').forEach((el) => {
      const n = +el.getAttribute('data-prog'), s = stats(n); if (!s) return;
      el.textContent = `${s.done}/${s.total} misiones · teardown ${s.tdDone}/${s.tdTotal}`;
      const bar = document.querySelector(`[data-bar="${n}"]`); if (bar) bar.style.width = (s.total ? Math.round(100 * s.done / s.total) : 0) + '%';
    });
  }
  const side_ = side;

  /* ---------- eventos ---------- */
  app.addEventListener('click', (e) => {
    const t = e.target.closest('[data-act]'); if (!t) return;
    const a = t.dataset.act;
    if (a === 'theme') { const c = S.get('theme', 'auto'), nx = c === 'auto' ? 'dark' : c === 'dark' ? 'light' : 'auto'; S.set('theme', nx); H.applyTheme(nx); H.toast('Tema: ' + { auto: 'automático', dark: 'oscuro', light: 'claro' }[nx]); }
    else if (a === 'menu') document.body.classList.toggle('menu-open');
    else if (a === 'scroll') { const el = document.getElementById(t.dataset.to); if (el) el.scrollIntoView({ behavior: 'smooth' }); }
    else if (a === 'garea') { const on = t.classList.toggle('primary'); document.querySelectorAll('#gareas .btn').forEach((b) => { if (b !== t) b.classList.remove('primary'); }); filterGlosario(on ? t.dataset.a : ''); }
    else if (a === 'fcshow') { shown = true; document.getElementById('fcbox').innerHTML = fcHtml(); }
    else if (a === 'fc') {
      const g = +t.dataset.g, key = 'fc.' + tk(cur.id), s = S.get(key, { b: 0, d: H.today() });
      if (g === 0) { S.set(key, { b: 0, d: H.today() }); queue.push(cur); }
      else { const b = Math.min(5, g === 3 ? s.b + 2 : g === 2 ? s.b + 1 : Math.max(1, s.b)); S.set(key, { b: b, d: H.addDays(H.today(), INTERVALS[b] || 1) }); }
      cur = queue.shift() || null; shown = false; document.getElementById('fcbox').innerHTML = fcHtml();
    }
    else if (a === 'exp') H.download('de-lab-progreso.json', JSON.stringify(S.all(), null, 2));
    else if (a === 'imp') H.pickFile((txt) => { try { const o = JSON.parse(txt); if (typeof o !== 'object' || !o) throw 0; if (confirm('Esto reemplaza tu progreso actual. ¿Continuar?')) { S.replace(o); route(); H.toast('Progreso importado'); } } catch (_) { H.toast('Archivo no válido'); } });
    else if (a === 'imp-eval') H.pickFile((txt) => { try { const o = JSON.parse(txt); if (o.tipo !== 'delab-resultados') throw 0; S.set('eval', o); route(); H.toast('Resultados importados'); } catch (_) { H.toast('No es un archivo de resultados'); } });
  });
  app.addEventListener('change', (e) => {
    const t = e.target; if (!t.matches('input[type=checkbox][data-path]')) return;
    S.set(t.dataset.path, t.checked);
    if (t.dataset.step) { const st = t.closest('.step'); if (st) st.classList.toggle('done', t.checked); refresh(); }
  });
  app.addEventListener('input', (e) => {
    const t = e.target;
    if (t.matches('textarea[data-path], input[type=text][data-path]')) S.set(t.dataset.path, t.value);
    else if (t.id === 'gq') filterGlosario(null, t.value);
  });
  let gArea = '';
  function filterGlosario(areaSel, q) {
    if (areaSel !== null && areaSel !== undefined) gArea = areaSel;
    const text = (q !== undefined ? q : (document.getElementById('gq') || {}).value || '').toLowerCase().trim();
    document.querySelectorAll('#glist .gcard').forEach((c) => { c.style.display = ((!gArea || c.dataset.a === gArea) && (!text || c.dataset.q.indexOf(text) >= 0)) ? '' : 'none'; });
  }

  window.addEventListener('hashchange', route);
  route();
})();
