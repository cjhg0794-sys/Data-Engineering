#!/usr/bin/env python3
"""Genera los dos HTML a partir de fuente/contenido/ (solo biblioteca estándar).

    python3 fuente/build.py

Salidas:
  estudiante.html                    -> lo único que recibe el estudiante
  solo_evaluador/evaluador.html      -> contiene claves de respuesta: NO compartir

Validaciones (el build falla si hay errores):
  - ids únicos, 25 proyectos en el mapa, campos obligatorios de los proyectos completos
  - todo [[término]] existe en el glosario
  - el radar es un contrato: el del paquete coincide con el del mapa y todo término del glosario está en algún radar
  - las misiones sin paquete traen en el mapa 'aprender' (3–6) y 'practicar' (3–5)
  - cada misión tiene al menos una pregunta en el banco
  - dónde se escribe cada cosa: todo bloque `code`, `consola` o `tarea` con código (y todo teardown con código) declara un
    "donde" válido (LUGARES en programa.py); los bloques ```lenguaje lugar``` dentro del texto también; los tipos de bloque existen
  - "linter de modernidad": patrones prohibidos (fuera del cementerio)
  - ninguna clave del evaluador se filtra al HTML del estudiante
Avisos (no frenan el build): radar > 18 términos, bloques de texto > 90 palabras, áreas del banco con < 3 preguntas,
definiciones del glosario > 45 palabras, patrones > 110 palabras.
"""
import importlib.util
import json
import re
import sys
from pathlib import Path

sys.dont_write_bytecode = True  # no dejar carpetas __pycache__ junto al contenido

FUENTE = Path(__file__).resolve().parent
RAIZ = FUENTE.parent
PLANT = FUENTE / "plantillas"
CONT = FUENTE / "contenido"

ERRORES, AVISOS = [], []


def err(msg):
    ERRORES.append(msg)


def aviso(msg):
    AVISOS.append(msg)


def cargar(path):
    spec = importlib.util.spec_from_file_location(path.stem, path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def textos(obj, ruta=""):
    """Itera (ruta, cadena) sobre cualquier estructura anidada."""
    if isinstance(obj, str):
        yield ruta, obj
    elif isinstance(obj, dict):
        for k, v in obj.items():
            yield from textos(v, f"{ruta}.{k}" if ruta else str(k))
    elif isinstance(obj, (list, tuple)):
        for i, v in enumerate(obj):
            yield from textos(v, f"{ruta}[{i}]")


PROHIBIDOS = [
    (r"SubDagOperator", "SubDAGs (eliminados en Airflow 3)"),
    (r"schedule_interval", "schedule_interval (usa schedule)"),
    (r"provide_context", "provide_context (Airflow 1.x)"),
    (r"dbutils\.fs\.mount", "mounts de DBFS (usa Unity Catalog / Volumes)"),
    (r"hive_metastore", "Hive metastore heredado (usa Unity Catalog)"),
    (r"AKIA[0-9A-Z]{16}", "llave de acceso de AWS en texto"),
    (r"aws_access_key_id\s*=", "llaves estáticas en código/config"),
    (r"\bMapReduce\b", "MapReduce"),
    (r"\bOozie\b", "Oozie"),
    (r"\bSqoop\b", "Sqoop"),
    (r"(?i)\bdocker\b", "Docker (decisión del programa: sin detalles de Docker)"),
]
RE_TERM = re.compile(r"\[\[([^\]|]+)(?:\|[^\]]+)?\]\]")


def main():
    prog = cargar(CONT / "programa.py")
    mapa = cargar(CONT / "mapa.py").MAPA
    glosario = cargar(CONT / "glosario.py").GLOSARIO
    patrones = cargar(CONT / "patrones.py").PATRONES
    cementerio = cargar(CONT / "cementerio.py").CEMENTERIO

    proyectos = {}
    for f in sorted(CONT.glob("p[0-9][0-9].py")) + [CONT / "sala.py"]:
        if not f.exists():
            continue
        mod = cargar(f)
        pid = mod.PROYECTO["id"]
        if pid in proyectos:
            err(f"proyecto duplicado: {pid}")
        proyectos[pid] = {"estudiante": mod.PROYECTO["estudiante"], "evaluador": mod.PROYECTO["evaluador"]}

    banco = []
    for f in sorted((CONT / "banco").glob("*.py")):
        banco.extend(cargar(f).BANCO)

    # ---------- validaciones ----------
    ns = [m["n"] for m in mapa if m["n"] >= 1]
    if sorted(ns) != list(range(1, 26)):
        err(f"el mapa debe tener los proyectos 1..25; tiene {sorted(ns)}")
    ids_q = [q["id"] for q in banco]
    dup = {i for i in ids_q if ids_q.count(i) > 1}
    if dup:
        err(f"ids de pregunta duplicados: {sorted(dup)}")
    claves = [t["k"].lower() for t in glosario]
    if len(set(claves)) != len(claves):
        err("términos duplicados en el glosario")
    gl = set(claves)

    for q in banco:
        for campo in ("id", "area", "tipo", "es", "intencion", "anclas"):
            if campo not in q:
                err(f"pregunta {q.get('id')}: falta '{campo}'")
        if set(q.get("anclas", {}).keys()) != {1, 2, 3, 4}:
            err(f"pregunta {q.get('id')}: anclas deben ser 1..4")
        if not q.get("es", "").rstrip().endswith("?"):
            aviso(f"pregunta {q['id']}: no termina en '?' (¿es abierta?)")

    for pid, pr in proyectos.items():
        e = pr["estudiante"]
        for campo in ("meta", "ticket", "aprender", "practicar", "radar", "arquitectura", "misiones", "cierre"):
            if campo not in e:
                err(f"{pid}: falta estudiante.{campo}")
        ids_m = [m["id"] for m in e.get("misiones", [])]
        if len(set(ids_m)) != len(ids_m):
            err(f"{pid}: ids de misión duplicados")
        ev = pr["evaluador"]
        suma = sum(c["pts"] for c in ev.get("checklist", []))
        if suma != 50:
            err(f"{pid}: la checklist del evaluador debe sumar 50 puntos (suma {suma})")
        for c in ev.get("conceptos_nucleo", []):
            if c["k"].lower() not in gl:
                err(f"{pid}: concepto núcleo '{c['k']}' no está en el glosario")
        for pq in ev.get("preguntas", []):
            for campo in ("id", "tipo", "es", "intencion", "anclas"):
                if campo not in pq:
                    err(f"{pid}: pregunta {pq.get('id')} sin '{campo}'")
            if set(pq.get("anclas", {}).keys()) != {1, 2, 3, 4}:
                err(f"{pid}: pregunta {pq.get('id')}: anclas deben ser 1..4")
        # términos enlazados deben existir
        for ruta, s in textos(pr):
            for m in RE_TERM.finditer(s):
                if m.group(1).strip().lower() not in gl:
                    err(f"{pid}: [[{m.group(1)}]] no existe en el glosario ({ruta})")

    # [[término]] en el resto del contenido (programa, mapa, glosario, patrones, banco)
    for nombre, obj in (("programa", (prog.ESTUDIANTE, prog.EVALUADOR)), ("mapa", mapa), ("glosario", glosario),
                        ("patrones", patrones), ("banco", banco)):
        for ruta, s in textos(obj):
            for m in RE_TERM.finditer(s):
                if m.group(1).strip().lower() not in gl:
                    err(f"{nombre}: [[{m.group(1)}]] no existe en el glosario ({ruta[:60]})")

    # cada término del radar de cada misión debe tener su entrada en el glosario
    for m in mapa:
        for t in m.get("radar", []):
            if t.strip().lower() not in gl:
                err(f"mapa P{m['n']}: el término de radar '{t}' no está en el glosario")
    for t in glosario:
        for campo in ("k", "es", "area", "def", "ask"):
            if not str(t.get(campo, "")).strip():
                err(f"glosario '{t.get('k')}': falta '{campo}'")

    # el radar es un contrato: el del paquete = el del mapa, y todo término del glosario se practica en alguna misión
    for m in mapa:
        pid = "sala" if m["n"] == 0 else f"p{m['n']:02d}"
        radar_mapa = {t.strip().lower(): t for t in m.get("radar", [])}
        if len(radar_mapa) != len(m.get("radar", [])):
            err(f"mapa {pid}: radar con términos repetidos")
        if len(radar_mapa) > 18:
            aviso(f"mapa {pid}: radar de {len(radar_mapa)} términos (> 18): ¿de verdad se practican todos?")
        if pid in proyectos:
            est = proyectos[pid]["estudiante"]
            radar_pack = {t.strip().lower(): t for t in est.get("radar", [])}
            sobran = sorted(radar_pack[k] for k in radar_pack.keys() - radar_mapa.keys())
            faltan = sorted(radar_mapa[k] for k in radar_mapa.keys() - radar_pack.keys())
            if sobran or faltan:
                err(f"{pid}: el radar del paquete no coincide con el del mapa (solo en el paquete: {sobran}; solo en el mapa: {faltan})")
            if not 3 <= len(est.get("aprender", [])) <= 6:
                aviso(f"{pid}: 'aprender' tiene {len(est.get('aprender', []))} ítems (lo normal es 3–6)")
            if not 3 <= len(est.get("practicar", [])) <= 5:
                aviso(f"{pid}: 'practicar' tiene {len(est.get('practicar', []))} ítems (lo normal es 3–5)")
        else:
            # misión aún sin paquete: el mapa es lo único que ve el estudiante, así que debe bastar para orientarse
            if not 3 <= len(m.get("practicar", [])) <= 5:
                err(f"mapa {pid}: 'practicar' debe tener 3–5 ítems (tiene {len(m.get('practicar', []))})")
            if not 3 <= len(m.get("aprender", [])) <= 6:
                err(f"mapa {pid}: 'aprender' debe tener 3–6 ítems (tiene {len(m.get('aprender', []))})")
    en_radar = {t.strip().lower() for m in mapa for t in m.get("radar", [])}
    for t in glosario:
        if t["k"].strip().lower() not in en_radar:
            err(f"glosario '{t['k']}': no está en el radar de ninguna misión (ubícalo donde se practica o elimínalo)")

    # cada misión necesita al menos una pregunta del banco y las preguntas apuntan a misiones que existen
    cubiertas = set()
    for q in banco:
        for n in q.get("proyectos", []):
            if n not in range(0, 26):  # 0 = Sala de máquinas
                err(f"pregunta {q['id']}: proyecto {n} no existe")
            cubiertas.add(n)
    for n in range(1, 26):
        if n not in cubiertas:
            err(f"misión {n}: ninguna pregunta del banco la cubre")
    por_area = {}
    for q in banco:
        por_area.setdefault(q["area"], []).append(q["id"])
    for area, ids in por_area.items():
        if len(ids) < 3:
            aviso(f"banco: el área '{area}' tiene solo {len(ids)} pregunta(s) (mínimo recomendado: 3)")

    # texto del estudiante: bloques de explicación cortos (el programa es práctica primero)
    for pid, pr in proyectos.items():
        for fase in pr["estudiante"].get("misiones", []):
            for b in fase.get("bloques", []):
                if b.get("t") == "txt" and len(b.get("md", "").split()) > 90:
                    aviso(f"{pid}/{fase['id']}: un bloque de texto supera las 90 palabras ({len(b['md'].split())})")


    # dónde se escribe cada cosa: todo bloque con código o con pasos declara su lugar (la interfaz lo muestra como etiqueta de color)
    lugares = getattr(prog, "LUGARES", {})
    if not lugares:
        err("programa: falta LUGARES")
    for k, v in lugares.items():
        for campo in ("i", "t", "d"):
            if not str(v.get(campo, "")).strip():
                err(f"LUGARES['{k}']: falta '{campo}'")
    TIPOS_BLOQUE = {"txt", "consola", "code", "tarea", "check", "ask", "cost", "warn", "nota", "hint", "tabla", "enlaces"}
    RUTAS = {"", "empezar", "datos", "stack", "sala", "p", "brujula", "cli", "glosario", "patrones", "cementerio", "repaso", "costos", "progreso"}

    def valida_bloque(ruta, b):
        t = b.get("t")
        if t not in TIPOS_BLOQUE:
            err(f"{ruta}: tipo de bloque desconocido '{t}' (la interfaz lo ignoraría)")
            return
        if (t in ("consola", "code") or (t == "tarea" and b.get("code"))) and b.get("donde") not in lugares:
            err(f"{ruta}: el bloque '{b.get('titulo') or t}' no declara un 'donde' válido (opciones: {', '.join(sorted(lugares))})")
        if t == "consola" and not b.get("pasos"):
            err(f"{ruta}: consola sin pasos")
        if t == "tabla":
            n = len(b.get("cols", []))
            if not n or not b.get("filas") or any(len(r) != n for r in b["filas"]):
                err(f"{ruta}: tabla mal formada (cada fila debe tener {n} celdas)")
            for r in b.get("filas", []):
                for c in r:
                    if str(c).startswith("@lugar:") and str(c)[7:] not in lugares:
                        err(f"{ruta}: la celda '{c}' apunta a un lugar que no existe")
        if t == "enlaces":
            for it in b.get("items", []):
                destino = it[0] if len(it) == 2 else ""
                if not (destino.startswith("http") or (destino.startswith("#/") and destino[2:].split("/")[0] in RUTAS)):
                    err(f"{ruta}: enlace inválido {it}")

    def valida_fences(ruta, s):
        dentro = False
        for linea in s.replace("\r", "").split("\n"):
            if linea.startswith("```"):
                if not dentro:
                    info = linea[3:].split()
                    if len(info) < 2 or info[1] not in lugares:
                        err(f"{ruta}: bloque de código dentro del texto sin lugar (escribe ```lenguaje lugar): «{linea}»")
                dentro = not dentro

    def valida_estudiante(pid, e):
        for m in e.get("misiones", []):
            for i, b in enumerate(m.get("bloques", [])):
                valida_bloque(f"{pid}/{m['id']}[{i}]", b)
        for t in e.get("cierre", {}).get("teardown", []):
            if t.get("code") and t.get("donde") not in lugares:
                err(f"{pid}/teardown: '{t['t'][:40]}' tiene código y no declara 'donde' válido")
        for d in e.get("datos", []):
            if d.get("url") and not d["url"].startswith("http"):
                err(f"{pid}/datos: la URL de '{d.get('nombre')}' debe empezar por http")
        for ruta, s in textos(e):
            if "```" in s and not ruta.endswith(".code"):
                valida_fences(f"{pid}/{ruta[:60]}", s)

    for pid, pr in proyectos.items():
        valida_estudiante(pid, pr["estudiante"])
    emp = getattr(prog, "EMPEZAR", None)
    if not emp:
        err("programa: falta EMPEZAR (la página «Antes de empezar»)")
    else:
        ids_sec = [x["id"] for x in emp.get("secciones", [])]
        if len(set(ids_sec)) != len(ids_sec):
            err("EMPEZAR: ids de sección duplicados")
        for sec in emp.get("secciones", []):
            for i, b in enumerate(sec.get("bloques", [])):
                valida_bloque(f"empezar/{sec['id']}[{i}]", b)
            for ruta, s in textos(sec):
                if "```" in s and not ruta.endswith(".code"):
                    valida_fences(f"empezar/{sec['id']}/{ruta[:50]}", s)
    for f in getattr(prog, "FUENTES_PENDIENTES", []):
        n = f.get("mision")
        if n not in range(0, 26):
            err(f"FUENTES_PENDIENTES: misión {n} no existe")
        if f.get("url") and not f["url"].startswith("http"):
            err(f"FUENTES_PENDIENTES: la URL de '{f.get('nombre')}' debe empezar por http")
        if ("sala" if n == 0 else f"p{n:02d}") in proyectos:
            aviso(f"FUENTES_PENDIENTES: la misión {n} ya tiene guía (sus datos salen del paquete); borra esta entrada")

    # términos del glosario: presupuesto de palabras
    for t in glosario:
        if len(t["def"].split()) > 45:
            aviso(f"glosario '{t['k']}': definición > 45 palabras")
    for p in patrones:
        n = sum(len(s.split()) for _, s in textos({k: v for k, v in p.items() if k != "id"}))
        if n > 110:
            aviso(f"patrón '{p['titulo']}': {n} palabras (> 110)")

    # linter de modernidad (todo excepto el cementerio)
    revisar = {
        "programa": (prog.ESTUDIANTE, prog.EVALUADOR),
        "mapa": mapa, "glosario": glosario, "patrones": patrones, "proyectos": proyectos, "banco": banco,
    }
    for ruta, s in textos(revisar):
        for patron, que in PROHIBIDOS:
            if re.search(patron, s):
                err(f"modernidad: {que} en {ruta[:80]}")

    if ERRORES:
        print("\nERRORES:")
        for e in ERRORES:
            print("  ✗", e)
        sys.exit(1)

    # ---------- cargas útiles ----------
    CAMPOS_EVALUADOR_MAPA = ("conceptos",)
    mapa_est = [{k: v for k, v in m.items() if k not in CAMPOS_EVALUADOR_MAPA} for m in mapa]
    base = {"glosario": glosario, "patrones": patrones, "cementerio": cementerio}
    est = dict(base, mapa=mapa_est)
    est["programa"] = prog.ESTUDIANTE
    est["proyectos"] = {pid: {"estudiante": pr["estudiante"]} for pid, pr in proyectos.items()}

    ev = dict(base, mapa=mapa)
    ev["programa"] = {**prog.ESTUDIANTE, **prog.EVALUADOR}
    ev["proyectos"] = proyectos
    ev["banco"] = banco

    # el estudiante nunca debe recibir claves del evaluador
    est_json = json.dumps(est, ensure_ascii=False)
    for marca in ("anclas", "repreguntas", "conceptos_nucleo", "checklist", "rubrica", "insignia"):
        if f'"{marca}"' in est_json:
            err(f"fuga: '{marca}' aparece en el HTML del estudiante")
    if ERRORES:
        for e in ERRORES:
            print("  ✗", e)
        sys.exit(1)

    css = (PLANT / "base.css").read_text(encoding="utf-8")
    comun = (PLANT / "common.js").read_text(encoding="utf-8")

    def render(plantilla, app_js, data):
        html = (PLANT / plantilla).read_text(encoding="utf-8")
        payload = json.dumps(data, ensure_ascii=False, separators=(",", ":"))
        payload = payload.replace("</", "<\\/").replace("<!--", "<\\!--").replace("\u2028", "\\u2028").replace("\u2029", "\\u2029")
        app = (PLANT / app_js).read_text(encoding="utf-8")
        html = html.replace("/*__CSS__*/", css).replace("/*__COMMON__*/", comun).replace("/*__APP__*/", app)
        return html.replace("/*__DATA__*/", payload)

    sal_est = RAIZ / "estudiante.html"
    sal_ev = RAIZ / "solo_evaluador" / "evaluador.html"
    sal_ev.parent.mkdir(exist_ok=True)
    sal_est.write_text(render("estudiante.html", "estudiante.js", est), encoding="utf-8")
    sal_ev.write_text(render("evaluador.html", "evaluador.js", ev), encoding="utf-8")

    completos = sorted(pid for pid in proyectos)
    print("OK")
    print(f"  {sal_est.relative_to(RAIZ)}  {sal_est.stat().st_size / 1024:.0f} KB")
    print(f"  {sal_ev.relative_to(RAIZ)}  {sal_ev.stat().st_size / 1024:.0f} KB")
    print(f"  proyectos completos: {completos} · mapa: {len(ns)}/25 · glosario: {len(glosario)} · patrones: {len(patrones)}"
          f" · cementerio: {len(cementerio)} · banco: {len(banco)} preguntas")
    if AVISOS:
        print("\nAvisos:")
        for a in AVISOS:
            print("  !", a)


if __name__ == "__main__":
    main()
