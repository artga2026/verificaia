<p align="center"><img src="assets/logo.png" alt="VerificaIA logo" width="220"></p>

# VerificaIA

**Catch the numbers the AI invented, with exact citations.**

![Local](https://img.shields.io/badge/local-yes-2ee6a8) ![No cloud](https://img.shields.io/badge/cloud-none-22d3ee) ![No API keys](https://img.shields.io/badge/API_keys-none-d4af37) ![Free on Agensi](https://img.shields.io/badge/Agensi-free-2ee6a8)

<p align="center"><img src="assets/github-banner.png" alt="VerificaIA banner" width="100%"></p>

<p align="center"><img src="assets/demo-report.png" alt="VerificaIA real demo output" width="100%"></p>

*By Gastón ArtGa · ARTGA — how, verified. Local · No cloud · No API keys.*

# VerificaIA

**ES** — Audita lo que afirma una IA contra su fuente. Entra un informe y los
datos fuente (CSV/TXT/MD); sale un informe determinista, afirmación por
afirmación: ✅ apoyada (con la cita exacta), ⚠️ sin apoyo, ❌ contradictoria.
Sin nube, sin claves, sin dependencias: Python 3 stdlib, todo local.

**EN** — Audits what an AI claims against its source. Feed it a report plus
source data (CSV/TXT/MD); get a deterministic claim-by-claim report:
✅ supported (exact source quote), ⚠️ unsupported, ❌ contradictory.
No cloud, no API keys, no dependencies: Python 3 stdlib, fully local.

**IT** — Verifica ciò che afferma un'IA rispetto alla fonte. Inserisci un
rapporto e i dati sorgente (CSV/TXT/MD); ottieni un rapporto deterministico,
affermazione per affermazione: ✅ supportata (citazione esatta), ⚠️ senza
supporto, ❌ contraddittoria. Nessun cloud, nessuna chiave, nessuna
dipendenza: Python 3 stdlib, tutto in locale.

## Uso / Usage / Uso

```bash
pip install .
verificaia examples/informe_ia.txt examples/fuente.csv
verificaia informe.txt fuente.csv --json
# sin instalar / without installing / senza installare:
PYTHONPATH=src python3 -m verificaia examples/informe_ia.txt examples/fuente.csv
```

Código de salida 1 si hay afirmaciones contradictorias (útil en CI/agentes).

## Ejemplo / Example / Esempio

Informe IA: *"Las ventas de enero fueron 120 unidades. El precio promedio
de enero fue 99 euros. El margen neto creció un 45 por ciento."*
Fuente CSV: `enero,120,25`

```text
- Apoyadas: 1   - Sin apoyo: 1   - Contradictorias: 1
✅ apoyada        "ventas de enero 120"   cita exacta: enero,120,25
❌ contradictoria "precio 99"            cita exacta: enero,120,25
⚠️ sin_apoyo      "margen 45%"           sin cita: no aparece en la fuente
```

Entiende números europeos (`12,5`, `1.234,56`) y fechas equivalentes
(`17/12/2026` = `2026-12-17`). Tests: `python3 -m unittest discover -s tests`.

## Límites honestos / Honest limits / Limiti onesti

Es determinista y simple a propósito: compara números, fechas y contexto
contra la fuente. No entiende ironía ni razonamiento complejo, y nunca
inventa una cita: si no está en la fuente, dice "sin apoyo".

Creado con ARTGA, el sistema multiagente de Gaston, dirigido por Muse.
Licencia MIT.
