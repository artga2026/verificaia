import sys, unittest
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent / "src"))
from verificaia.core import audit, render_markdown

SRC = "mes,ventas\nenero,120\nprecio promedio enero,25 euros\nLa tienda de Milan abrio en 2019\n"

class TestAudit(unittest.TestCase):
    def verdicts(self, report):
        return [a["veredicto"] for a in audit(report, SRC)["afirmaciones"]]

    def test_apoyada_con_cita_exacta(self):
        r = audit("Las ventas de enero fueron 120 unidades.", SRC)
        self.assertEqual(r["afirmaciones"][0]["veredicto"], "apoyada")
        self.assertEqual(r["afirmaciones"][0]["cita_fuente"], "enero,120")

    def test_contradictoria_numero_distinto(self):
        self.assertEqual(self.verdicts("El precio promedio de enero fue 99 euros."),
                         ["contradictoria"])

    def test_sin_apoyo_no_inventa_cita(self):
        r = audit("El margen neto crecio un 45 por ciento.", SRC)
        self.assertEqual(r["afirmaciones"][0]["veredicto"], "sin_apoyo")
        self.assertEqual(r["afirmaciones"][0]["cita_fuente"], "")

    def test_decimal_con_coma_en_texto(self):
        src = "El precio promedio de enero es 12,5 euros.\n"
        self.assertEqual([a["veredicto"] for a in
                          audit("El precio promedio de enero fue 12,5 euros.", src)["afirmaciones"]],
                         ["apoyada"])
        self.assertEqual([a["veredicto"] for a in
                          audit("El precio promedio de enero fue 99,5 euros.", src)["afirmaciones"]],
                         ["contradictoria"])

    def test_miles_europeos(self):
        src = "Las ventas totales de enero fueron 1.234,56 euros.\n"
        self.assertEqual([a["veredicto"] for a in
                          audit("Las ventas totales de enero fueron 1234.56 euros.", src)["afirmaciones"]],
                         ["apoyada"])

    def test_fechas_equivalentes_y_distintas(self):
        src = "La tienda de Milan abrio el 2026-12-17.\n"
        self.assertEqual([a["veredicto"] for a in
                          audit("La tienda de Milan abrio el 17/12/2026.", src)["afirmaciones"]],
                         ["apoyada"])
        self.assertEqual([a["veredicto"] for a in
                          audit("La tienda de Milan abrio el 18/12/2026.", src)["afirmaciones"]],
                         ["contradictoria"])

    def test_csv_sigue_siendo_csv(self):
        # 120,25 en CSV son dos celdas, no el decimal 120.25
        r = audit("Las ventas de enero fueron 120 unidades.", SRC)
        self.assertEqual(r["afirmaciones"][0]["veredicto"], "apoyada")

    def test_resumen_y_markdown(self):
        r = audit(Path(__file__).parent.parent.joinpath("examples/informe_ia.txt").read_text(),
                  Path(__file__).parent.parent.joinpath("examples/fuente.csv").read_text())
        self.assertEqual(sum(r["resumen"].values()), len(r["afirmaciones"]))
        self.assertIn("Informe VerificaIA", render_markdown(r))

if __name__ == "__main__":
    unittest.main()
