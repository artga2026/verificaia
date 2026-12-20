# VerificaIA — skill para agentes

Usá esta skill antes de entregar un informe, catálogo o análisis generado
con IA cuando existan datos fuente.

## Cuándo
- El usuario pide validar cifras de un texto contra CSV/TXT/MD.
- Vas a entregar afirmaciones con números/fechas y hay una fuente.

## Cómo
1. Guardá informe y fuente en archivos locales.
2. Ejecutá: `PYTHONPATH=src python3 -m verificaia informe.txt fuente.csv`
3. Reportá apoyadas / sin apoyo / contradictorias con la cita exacta.
4. Nunca afirmes como verificado lo que salga "sin apoyo"; corregí o
   retirá lo contradictorio antes de entregar.

Sin nube, sin claves, sin enviar datos fuera de la máquina.
