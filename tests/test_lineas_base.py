import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

from marco.lineas_base import _revisar_citas, ejecutar_agente_unico, ejecutar_sin_registro, vistas_por_nombre
from marco.modelo import leer
import comparar

ESC = {"atributo":"rendimiento","fuente":"Usuario","estimulo":"Consulta","artefacto":"Catálogo",
       "entorno":"Normal","respuesta":"Devuelve ficha","medida":"1 s"}
DEC = {"contexto":"Consultas repetidas","tactica":"Caché","tactica_catalogo":"rendimiento: caché o réplicas de datos",
       "alternativa":"Lectura directa","consecuencias":"Posible desfase"}

LIBRE = [
    {"drivers":[{"id":"DRV-1","tipo":"calidad","texto":"Responder en un segundo.","priorizado":True},
                {"id":"DRV-2","tipo":"funcional","texto":"Buscar fichas.","priorizado":True}]},
    {"escenarios":[dict(ESC,id="ESC-1",driver="DRV-1")]},
    dict(DEC,id="DEC-1",objetivo="SISTEMA",motivada_por=["DRV-1"],escenarios=["ESC-1"],
         nuevos_elementos=[{"id":"ELM-1","nombre":"Consultas"},{"id":"ELM-2","nombre":"Caché"}]),
    # La conversación olvida el nombre exacto y cita un escenario que nunca existió.
    {"componentes":[{"origen":"Servicio de consultas","destino":"Caché","mensaje":"Buscar"}],
     "secuencia":[{"origen":"Servicio de consultas","destino":"Caché","mensaje":"Buscar"}]},
]

UNICO = {"drivers":[{"tipo":"calidad","texto":"Responder en un segundo.","priorizado":True}],
         "escenarios":[dict(ESC,driver="DRV-01")],
         "iteraciones":[dict(DEC,objetivo="SISTEMA",motivada_por=["DRV-01"],escenarios=["ESC-01"],
                             nuevos_elementos=["Consultas","Caché"])],
         "componentes":[{"origen":"Consultas","destino":"Caché","mensaje":"Buscar"}],
         "secuencia":[{"origen":"Consultas","destino":"Caché","mensaje":"Buscar"}]}


class LineasBase(unittest.TestCase):
    def preparar(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        base = Path(tmp.name)
        (base/"caso.txt").write_text("Consulta de fichas en un segundo.", encoding="utf-8")
        for objetivo, valor in [("marco.lineas_base.compilador", ["java"]), ("marco.auditoria.compilar", b"<svg/>")]:
            p = patch(objetivo, return_value=valor)
            p.start()
            self.addCleanup(p.stop)
        version = patch("marco.lineas_base.subprocess.run")
        version.start().return_value.stdout = b"PlantUML version prueba"
        self.addCleanup(version.stop)
        return base

    def test_sin_registro_conserva_los_errores_de_la_conversacion(self):
        base = self.preparar()
        with patch("marco.modelo.Modelo.llamar", side_effect=[json.dumps(x) for x in LIBRE]):
            info = ejecutar_sin_registro(base/"caso.txt", base/"lote/caso", "prueba", "local", iteraciones=1)
        self.assertEqual(info["estado"], "completado")
        with patch("comparar.compilar_cache", return_value=b"<svg/>"):
            fila = comparar.medir(base/"lote/caso", ["java"])
        self.assertEqual(fila["condicion"], "sin-registro")
        self.assertEqual(fila["cobertura_drivers"], [1, 2])
        # "Servicio de consultas" no es un elemento diseñado: dos menciones sin resolver por vista.
        self.assertEqual(fila["menciones_resueltas"], [4, 8])
        self.assertEqual(fila["elementos_huerfanos"], [1, 2])
        self.assertEqual(fila["elementos_omitidos"], [1, 2])

    def test_agente_unico_recibe_hallazgos_y_corrige(self):
        base = self.preparar()
        mala = dict(UNICO, iteraciones=[dict(UNICO["iteraciones"][0], tactica_catalogo="seguridad: cifrar datos")])
        with patch("marco.modelo.Modelo.llamar", side_effect=[json.dumps(mala), json.dumps(UNICO)]) as llamada:
            info = ejecutar_agente_unico(base/"caso.txt", base/"lote/caso", "prueba", "local", iteraciones=1)
        self.assertEqual(info["estado"], "valido")
        self.assertEqual(info["correcciones"], 1)
        self.assertIn("R9", llamada.call_args.args[1]["correccion"]["error_del_verificador"])
        r = leer(base/"lote/caso/registro.json")
        self.assertEqual([e["id"] for e in r["elementos"]], ["ELM-01", "ELM-02"])
        with patch("comparar.compilar_cache", return_value=b"<svg/>"):
            fila = comparar.medir(base/"lote/caso", ["java"])
        self.assertEqual(fila["menciones_resueltas"], [8, 8])
        self.assertEqual(fila["elementos_huerfanos"], [0, 2])

    def test_vistas_por_nombre_asigna_alias_estables(self):
        v = vistas_por_nombre({"componentes":[{"origen":"A","destino":"B","mensaje":"m"}]})["componentes"]
        self.assertIn('component "A" as P_01', v)
        self.assertIn("P_01 -> P_02 : m", v)

    def test_unico_recibe_diagnostico_explicito(self):
        drivers = [{"id": "DRV-01", "tipo": "funcional", "texto": "Reservar"},
                   {"id": "DRV-02", "tipo": "calidad", "texto": "Responder rápido"}]
        with self.assertRaisesRegex(ValueError, r"DRV-02 \(Responder rápido\).*falta el escenario de DRV-02.*'Reservar'"):
            _revisar_citas([{"driver": "Reservar"}], drivers)
        _revisar_citas([{"driver": "DRV-02"}], drivers)


if __name__ == "__main__":
    unittest.main()
