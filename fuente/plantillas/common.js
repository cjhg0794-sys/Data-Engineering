/* DE Lab · utilidades compartidas (sin dependencias, funciona offline con file://) */
(function (global) {
  'use strict';

  var GLOSS = {}, LUG = {};
  function esc(s) {
    return String(s == null ? '' : s).replace(/[&<>"']/g, function (c) {
      return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c];
    });
  }
  function setGlossary(list) {
    GLOSS = {};
    (list || []).forEach(function (t) { GLOSS[t.k.toLowerCase()] = t; });
  }
  function getTerm(k) { return GLOSS[String(k).toLowerCase()]; }
  /* Lugares de ejecución: etiqueta de color que dice DÓNDE se escribe o se pega algo */
  function setLugares(o) { LUG = o || {}; }
  function lugarPill(k) {
    if (!k) return '';
    var l = LUG[k];
    if (!l) return '<span class="lg lg-x">' + esc(k) + '</span>';
    return '<span class="lg lg-' + esc(k) + '" title="' + esc(String(l.d || '').replace(/\*/g, '')) + '">' + esc(l.i) + ' ' + esc(l.t) + '</span>';
  }

  /* ---------- Markdown mínimo: **negrita**, *cursiva*, `código`, [txt](url), [[término]] ---------- */
  function termHtml(k, label) {
    var t = getTerm(k);
    var text = label || esc(t ? t.k : k);
    if (!t) return '<span class="term soft">' + text + '</span>';
    return '<a class="term" href="#/glosario/' + encodeURIComponent(t.k) + '" data-term="' + esc(t.k) + '">' + text + '</a>';
  }
  function inline(raw) {
    var s = esc(raw);
    var codes = [];
    s = s.replace(/`([^`]+)`/g, function (_, c) { codes.push(c); return '\u0001' + (codes.length - 1) + '\u0001'; });
    s = s.replace(/\*\*([^*]+)\*\*/g, '<strong>$1</strong>');
    s = s.replace(/(^|[\s(])\*([^*\s][^*]*?)\*(?=[\s).,;:!?]|$)/g, '$1<em>$2</em>');
    s = s.replace(/\[\[([^\]|]+)(?:\|([^\]]+))?\]\]/g, function (_, k, l) { return termHtml(k.trim(), l); });
    s = s.replace(/\[([^\]]+)\]\((https?:\/\/[^)\s]+)\)/g, '<a href="$2" target="_blank" rel="noopener noreferrer">$1</a>');
    s = s.replace(/\u0001(\d+)\u0001/g, function (_, i) { return '<code>' + codes[+i] + '</code>'; });
    return s;
  }
  function codeBlock(code, lang, title, donde) {
    return '<div class="code' + (donde ? ' lg-' + esc(donde) : '') + '"><div class="code-h">' + lugarPill(donde) + '<span class="ct">' +
      esc(title || lang || 'texto') + (title && lang ? ' · ' + esc(lang) : '') +
      '</span><button class="copy" type="button" data-copy>Copiar</button></div><pre><code>' + esc(code) + '</code></pre></div>';
  }
  function md(src) {
    if (!src) return '';
    var lines = String(src).replace(/\r/g, '').split('\n');
    var out = [], para = [], i = 0;
    function flush() { if (para.length) { out.push('<p>' + inline(para.join(' ')) + '</p>'); para = []; } }
    while (i < lines.length) {
      var line = lines[i];
      if (/^```/.test(line)) {
        flush();
        var info = line.replace(/^```/, '').trim().split(/\s+/), lang = info[0] || '', buf = [];
        i++;
        while (i < lines.length && !/^```/.test(lines[i])) { buf.push(lines[i]); i++; }
        i++;
        out.push(codeBlock(buf.join('\n'), lang, '', info[1] || ''));  /* ```lenguaje lugar */
        continue;
      }
      if (/^>\s?/.test(line)) {
        flush();
        var qb = [];
        while (i < lines.length && /^>\s?/.test(lines[i])) { qb.push(lines[i].replace(/^>\s?/, '')); i++; }
        out.push('<blockquote>' + md(qb.join('\n')) + '</blockquote>');
        continue;
      }
      if (/^\s*\|.*\|\s*$/.test(line) && i + 1 < lines.length && /^\s*\|?\s*:?-{2,}:?\s*(\|\s*:?-{2,}:?\s*)*\|?\s*$/.test(lines[i + 1])) {
        flush();
        var cells = function (l) { return l.trim().replace(/^\|/, '').replace(/\|$/, '').split('|').map(function (c) { return c.trim(); }); };
        var head = cells(line), rows = [];
        i += 2;
        while (i < lines.length && /^\s*\|.*\|\s*$/.test(lines[i])) { rows.push(cells(lines[i])); i++; }
        out.push('<div class="tblwrap"><table class="tbl"><thead><tr>' + head.map(function (c) { return '<th>' + inline(c) + '</th>'; }).join('') + '</tr></thead><tbody>' +
          rows.map(function (r) { return '<tr>' + r.map(function (c) { return '<td>' + inline(c) + '</td>'; }).join('') + '</tr>'; }).join('') + '</tbody></table></div>');
        continue;
      }
      if (/^\s*[-*] /.test(line)) {
        flush();
        var items = [];
        while (i < lines.length && /^\s*[-*] /.test(lines[i])) { items.push(lines[i].replace(/^\s*[-*] /, '')); i++; }
        out.push('<ul>' + items.map(function (t) { return '<li>' + inline(t) + '</li>'; }).join('') + '</ul>');
        continue;
      }
      if (/^\s*\d+\. /.test(line)) {
        flush();
        var its = [];
        while (i < lines.length && /^\s*\d+\. /.test(lines[i])) { its.push(lines[i].replace(/^\s*\d+\. /, '')); i++; }
        out.push('<ol>' + its.map(function (t) { return '<li>' + inline(t) + '</li>'; }).join('') + '</ol>');
        continue;
      }
      if (/^\s*$/.test(line)) { flush(); i++; continue; }
      para.push(line.trim());
      i++;
    }
    flush();
    return out.join('');
  }

  /* ---------- Almacenamiento (localStorage con respaldo en memoria) ---------- */
  function makeStore(ns) {
    var key = 'delab.' + ns, mem = null, state;
    function load() { try { return JSON.parse(localStorage.getItem(key)) || {}; } catch (e) { return mem || {}; } }
    function save() { try { localStorage.setItem(key, JSON.stringify(state)); } catch (e) { mem = state; } }
    state = load();
    return {
      get: function (path, def) {
        var o = state, ks = path.split('.');
        for (var i = 0; i < ks.length; i++) { if (o == null || typeof o !== 'object') return def; o = o[ks[i]]; }
        return o === undefined ? def : o;
      },
      set: function (path, val) {
        var ks = path.split('.'), o = state;
        for (var i = 0; i < ks.length - 1; i++) { if (typeof o[ks[i]] !== 'object' || o[ks[i]] === null) o[ks[i]] = {}; o = o[ks[i]]; }
        o[ks[ks.length - 1]] = val;
        save();
      },
      all: function () { return state; },
      replace: function (obj) { state = obj || {}; save(); }
    };
  }

  /* ---------- Diagrama de flujo (SVG) ---------- */
  var KIND = { src: '🌐', store: '🪣', proc: '⚙️', serve: '📊', orch: '🕹️', sec: '🔐', ops: '📟' };
  function flow(spec) {
    var W = 176, H = 58, GX = 46, GY = 34, PAD = 10, nodes = spec.nodes;
    var cols = Math.max.apply(null, nodes.map(function (n) { return n.col; })) + 1;
    var rows = Math.max.apply(null, nodes.map(function (n) { return n.row || 0; })) + 1;
    var width = PAD * 2 + cols * W + (cols - 1) * GX, height = PAD * 2 + rows * H + (rows - 1) * GY;
    var pos = {};
    nodes.forEach(function (n) { pos[n.id] = { x: PAD + n.col * (W + GX), y: PAD + (n.row || 0) * (H + GY) }; });
    var svg = '<svg class="flow" viewBox="0 0 ' + width + ' ' + height + '" role="img" aria-label="' + esc(spec.title || 'Arquitectura') + '">' +
      '<defs><marker id="ah" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse"><path d="M0 0L10 5L0 10z" class="ah"/></marker></defs>';
    (spec.edges || []).forEach(function (e) {
      var a = pos[e[0]], b = pos[e[1]];
      if (!a || !b) return;
      var x1, y1, x2, y2, d, dx;
      if (b.x > a.x) { x1 = a.x + W; y1 = a.y + H / 2; x2 = b.x; y2 = b.y + H / 2; dx = (x2 - x1) / 2; d = 'M' + x1 + ' ' + y1 + ' C' + (x1 + dx) + ' ' + y1 + ' ' + (x2 - dx) + ' ' + y2 + ' ' + x2 + ' ' + y2; }
      else if (b.x < a.x) { x1 = a.x; y1 = a.y + H / 2; x2 = b.x + W; y2 = b.y + H / 2; dx = (x1 - x2) / 2; d = 'M' + x1 + ' ' + y1 + ' C' + (x1 - dx) + ' ' + y1 + ' ' + (x2 + dx) + ' ' + y2 + ' ' + x2 + ' ' + y2; }
      else if (b.y > a.y) { x1 = a.x + W / 2; y1 = a.y + H; x2 = x1; y2 = b.y; d = 'M' + x1 + ' ' + y1 + ' L' + x2 + ' ' + y2; }
      else { x1 = a.x + W / 2; y1 = a.y; x2 = x1; y2 = b.y + H; d = 'M' + x1 + ' ' + y1 + ' L' + x2 + ' ' + y2; }
      svg += '<path d="' + d + '" class="edge" marker-end="url(#ah)"/>';
      if (e[2]) {
        if (x1 === x2) svg += '<text class="elb" x="' + (x1 + 8) + '" y="' + (((y1 + y2) / 2) + 4) + '" text-anchor="start">' + esc(e[2]) + '</text>';
        else svg += '<text class="elb" x="' + ((x1 + x2) / 2) + '" y="' + (((y1 + y2) / 2) - 6) + '" text-anchor="middle">' + esc(e[2]) + '</text>';
      }
    });
    nodes.forEach(function (n) {
      var p = pos[n.id];
      svg += '<g class="node k-' + (n.kind || 'proc') + '" transform="translate(' + p.x + ' ' + p.y + ')"><title>' + esc(n.label + (n.sub ? ' — ' + n.sub : '')) + '</title>' +
        '<rect width="' + W + '" height="' + H + '" rx="10"/><rect class="bar" width="5" height="' + H + '" rx="2"/>' +
        '<text class="ic" x="14" y="' + (H / 2 + 6) + '">' + (KIND[n.kind] || KIND.proc) + '</text>' +
        '<text class="lb" x="42" y="' + (n.sub ? 25 : 34) + '">' + esc(n.label) + '</text>' +
        (n.sub ? '<text class="sb" x="42" y="43">' + esc(n.sub) + '</text>' : '') + '</g>';
    });
    return svg + '</svg>';
  }

  function segBar(items, label, color) {
    return '<div class="seg" style="--sc:' + color + '" role="img" aria-label="' + esc(label || '') + '">' +
      items.map(function (i) { return '<span class="sg ' + i.state + '" title="' + esc(i.label || '') + '"></span>'; }).join('') + '</div>';
  }

  /* ---------- utilidades ---------- */
  function toast(msg) {
    var old = document.querySelector('.toast'); if (old) old.remove();
    var el = document.createElement('div'); el.className = 'toast'; el.setAttribute('role', 'status'); el.textContent = msg;
    document.body.appendChild(el); setTimeout(function () { el.remove(); }, 1800);
  }
  function copyText(text) {
    if (navigator.clipboard && navigator.clipboard.writeText) return navigator.clipboard.writeText(text);
    return new Promise(function (res) {
      var ta = document.createElement('textarea'); ta.value = text; document.body.appendChild(ta); ta.select();
      try { document.execCommand('copy'); } catch (e) { /* noop */ } ta.remove(); res();
    });
  }
  function download(name, text, mime) {
    var b = new Blob([text], { type: mime || 'application/json' });
    var a = document.createElement('a'); a.href = URL.createObjectURL(b); a.download = name;
    document.body.appendChild(a); a.click();
    setTimeout(function () { URL.revokeObjectURL(a.href); a.remove(); }, 500);
  }
  function pickFile(cb) {
    var i = document.createElement('input'); i.type = 'file'; i.accept = 'application/json,.json';
    i.onchange = function () { var f = i.files[0]; if (!f) return; var r = new FileReader(); r.onload = function () { cb(String(r.result)); }; r.readAsText(f); };
    i.click();
  }
  function applyTheme(t) {
    if (t === 'light' || t === 'dark') document.documentElement.setAttribute('data-theme', t);
    else document.documentElement.removeAttribute('data-theme');
  }
  function ymd(d) { return d.getFullYear() + '-' + ('0' + (d.getMonth() + 1)).slice(-2) + '-' + ('0' + d.getDate()).slice(-2); }
  function today() { return ymd(new Date()); }
  function addDays(iso, n) { var p = iso.split('-'); var d = new Date(+p[0], +p[1] - 1, +p[2]); d.setDate(d.getDate() + n); return ymd(d); }

  /* ---------- popover de términos + copiar código ---------- */
  function hidePop() { var p = document.getElementById('pop'); if (p) p.remove(); }
  function showPop(a) {
    hidePop();
    var t = getTerm(a.getAttribute('data-term')); if (!t) return;
    var p = document.createElement('div'); p.id = 'pop'; p.setAttribute('role', 'dialog');
    p.innerHTML = '<strong>' + esc(t.k) + '</strong>' + (t.es ? ' · <em>' + esc(t.es) + '</em>' : '') +
      '<p>' + inline(t.def) + '</p>' + (t.ask ? '<p class="muted">Te lo preguntan: “' + esc(t.ask) + '”</p>' : '') +
      '<a href="#/glosario/' + encodeURIComponent(t.k) + '">Abrir en el glosario →</a>';
    document.body.appendChild(p);
    var r = a.getBoundingClientRect();
    p.style.top = (r.bottom + window.scrollY + 8) + 'px';
    p.style.left = Math.max(8, Math.min(r.left + window.scrollX, window.innerWidth - 356)) + 'px';
  }
  document.addEventListener('click', function (e) {
    var t = e.target;
    var a = t.closest && t.closest('a.term[data-term]');
    if (a) { e.preventDefault(); showPop(a); return; }
    if (!(t.closest && t.closest('#pop'))) hidePop();
    var c = t.closest && t.closest('[data-copy]');
    if (c) {
      var code = c.closest('.code').querySelector('code');
      copyText(code.textContent).then(function () { c.textContent = '¡Copiado!'; setTimeout(function () { c.textContent = 'Copiar'; }, 1200); });
    }
  });
  document.addEventListener('keydown', function (e) { if (e.key === 'Escape') hidePop(); });

  global.DE = {
    esc: esc, inline: inline, md: md, codeBlock: codeBlock, setGlossary: setGlossary, getTerm: getTerm, setLugares: setLugares, lugarPill: lugarPill,
    makeStore: makeStore, flow: flow, segBar: segBar, toast: toast, copyText: copyText,
    download: download, pickFile: pickFile, applyTheme: applyTheme, today: today, addDays: addDays
  };
})(window);
