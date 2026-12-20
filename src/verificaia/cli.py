import argparse, json, sys
from pathlib import Path
from .core import audit, render_markdown

def main(argv=None):
    p = argparse.ArgumentParser(prog="verificaia",
        description="Audita afirmaciones de un informe IA contra su fuente (CSV/TXT/MD).")
    p.add_argument("informe", help="texto/informe generado por IA")
    p.add_argument("fuente", help="datos fuente CSV/TXT/MD")
    p.add_argument("--json", action="store_true", help="salida JSON")
    a = p.parse_args(argv)
    result = audit(Path(a.informe).read_text(encoding="utf-8"),
                   Path(a.fuente).read_text(encoding="utf-8"))
    print(json.dumps(result, ensure_ascii=False, indent=2) if a.json
          else render_markdown(result))
    return 1 if result["resumen"]["contradictoria"] else 0

if __name__ == "__main__":
    sys.exit(main())
