"""Nucleo determinista: sin nube, sin claves, sin inventar.

Reglas honestas:
- Extrae afirmaciones (oraciones) con numeros, fechas o nombres propios.
- Busca los valores en la fuente (CSV/TXT/MD leido como texto).
- apoyada: todos los numeros de la afirmacion aparecen en la fuente y
  al menos un termino clave coincide; cita = linea exacta de la fuente.
- contradictoria: la afirmacion comparte contexto con una linea de la
  fuente pero un numero difiere del de esa linea.
- sin_apoyo: no aparece en la fuente. Nunca se inventa una cita.
"""
import re
import unicodedata

# Numeros: 120 | 12,5 | 12.5 | 1.234,56 | 1,234.56
NUM_RE = re.compile(r"\d{1,3}(?:[.,]\d{3})+(?:[.,]\d+)?|\d+(?:[.,]\d+)?")
DATE_RE = re.compile(r"\b\d{4}-\d{2}-\d{2}\b|\b\d{1,2}[/-]\d{1,2}(?:[/-]\d{2,4})?\b")
NAME_RE = re.compile(r"\b[A-ZÁÉÍÓÚÑ][a-záéíóúñ]{2,}(?:\s+[A-ZÁÉÍÓÚÑ][a-záéíóúñ]{2,})*\b")
STOP = set("para con los las una uno del que por como mas más este esta esto son fue han hay sus sin sobre entre hasta desde donde cuando también tambien".split())

def _norm(s):
    s = unicodedata.normalize("NFKD", s.lower())
    return "".join(c for c in s if not unicodedata.combining(c))

def _num(s):
    # 1.234,56 (ES/IT) y 1,234.56 (EN): el ultimo separador es el decimal
    if "," in s and "." in s:
        if s.rfind(",") > s.rfind("."):
            return float(s.replace(".", "").replace(",", "."))
        return float(s.replace(",", ""))
    return float(s.replace(",", "."))

def _norm_date(s):
    """17/12/2026, 17-12-26 y 2026-12-17 son la misma fecha."""
    parts = re.split(r"[/-]", s)
    try:
        if len(parts[0]) == 4:            # ISO
            y, m, d = (int(p) for p in parts)
        elif len(parts) == 3:
            d, m, y = (int(p) for p in parts)
            if y < 100:
                y += 2000
        else:
            d, m = (int(p) for p in parts)
            return (None, m, d)
    except ValueError:
        return None
    if not (1 <= m <= 12 and 1 <= d <= 31):
        return None
    return (y, m, d)

def _dates(text):
    return [d for d in (_norm_date(x) for x in DATE_RE.findall(text)) if d]

def _is_csv(lines):
    """CSV si la cabecera son celdas simples y casi todas las filas
    repiten la misma cantidad de comas. Si no, es texto: ahi la coma
    de 12,5 es decimal y no separador."""
    if len(lines) < 2 or "," not in lines[0]:
        return False
    if any(" " in c.strip() for c in lines[0].split(",")):
        return False
    n = lines[0].count(",")
    same = sum(1 for l in lines if l.count(",") == n)
    return same >= max(2, int(len(lines) * 0.6))

def _line_nums(line, csv=False):
    # Sin fechas: sus numeros no cuentan como cifras sueltas
    line = DATE_RE.sub(" ", line)
    if csv and "," in line:
        out = []
        for cell in line.split(","):
            out += [_num(n) for n in NUM_RE.findall(cell.strip())]
        return out
    return [_num(n) for n in NUM_RE.findall(line)]

def split_claims(text):
    parts = re.split(r"(?<=[.!?])\s+|\n+", text)
    claims = []
    for p in parts:
        p = p.strip(" \t-•*")
        if len(p) < 8:
            continue
        if NUM_RE.search(p) or DATE_RE.search(p) or len(NAME_RE.findall(p)) >= 1:
            claims.append(p)
    return claims

def _keywords(claim):
    words = re.findall(r"[a-záéíóúñ]{4,}", _norm(claim))
    return [w for w in words if w not in STOP]

def audit(report_text, source_text):
    lines = [l.strip() for l in source_text.splitlines() if l.strip()]
    csv = _is_csv(lines)
    # En CSV, la cabecera da contexto a cada fila (la cita sigue siendo la fila exacta)
    header = lines[0] if csv else ""
    norm_lines = [_norm((header + " " + l) if header and i else l)
                  for i, l in enumerate(lines)]
    results = []
    for claim in split_claims(report_text):
        dates = _dates(claim)
        nums = [_num(n) for n in NUM_RE.findall(DATE_RE.sub(" ", claim))]
        keys = _keywords(claim)
        best, best_score = None, 0
        for i, nl in enumerate(norm_lines):
            score = sum(1 for k in keys if k in nl)
            line_nums = _line_nums(lines[i], csv)
            if nums and any(abs(n - m) < 1e-9 for n in nums for m in line_nums):
                score += 2
            if dates and any(d in _dates(lines[i]) for d in dates):
                score += 2
            if score > best_score:
                best, best_score = i, score
        verdict, cita = "sin_apoyo", ""
        if best is not None and best_score >= 1:
            src_nums = _line_nums(lines[best], csv)
            src_dates = _dates(lines[best])
            nums_ok = all(any(abs(n - m) < 1e-9 for m in src_nums) for n in nums)
            dates_ok = all(d in src_dates for d in dates)
            if (nums or dates) and nums_ok and dates_ok and (src_nums or src_dates):
                verdict, cita = "apoyada", lines[best]
            elif (nums and src_nums and not nums_ok) or \
                    (dates and src_dates and not dates_ok):
                verdict, cita = "contradictoria", lines[best]
            elif not nums and not dates and best_score >= 3:
                verdict, cita = "apoyada", lines[best]
        results.append({"afirmacion": claim, "veredicto": verdict, "cita_fuente": cita})
    resumen = {v: sum(1 for r in results if r["veredicto"] == v)
               for v in ("apoyada", "sin_apoyo", "contradictoria")}
    return {"resumen": resumen, "afirmaciones": results}

def render_markdown(result):
    r = result["resumen"]
    out = ["# Informe VerificaIA", "",
           f"- Apoyadas: {r['apoyada']}", f"- Sin apoyo: {r['sin_apoyo']}",
           f"- Contradictorias: {r['contradictoria']}", ""]
    icon = {"apoyada": "✅", "sin_apoyo": "⚠️", "contradictoria": "❌"}
    for a in result["afirmaciones"]:
        out.append(f"## {icon[a['veredicto']]} {a['veredicto']}")
        out.append(f"> {a['afirmacion']}")
        if a["cita_fuente"]:
            out.append(f"\nCita exacta de la fuente: `{a['cita_fuente']}`")
        else:
            out.append("\nSin cita: no aparece en la fuente.")
        out.append("")
    return "\n".join(out)
