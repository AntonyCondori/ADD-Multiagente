"""Mide con las mismas fórmulas las ejecuciones de cualquier condición (registro, sin-registro, agente-unico).

Las métricas se calculan después de la generación, a partir de registro.json y de las vistas .puml,
sin usar el verificador del flujo. Así la condición sin registro se mide igual que la propuesta.

    python comparar.py corridas/registro corridas/sin-registro corridas/agente-unico --salida informe/comparacion.json
"""
import argparse
import csv
from functools import lru_cache
from pathlib import Path
import re
import statistics

from marco.auditoria import compilar, compilador
from marco.contratos import partes_faltantes
from marco.diseno import etiqueta
from marco.modelo import guardar, leer
from marco.tacticas import atributos_relacionados, revisar_r9

DECL = re.compile(r'(?:component|participant) "([^"]+)" as (\w+)')
FLECHA = re.compile(r"(\w+) -> (\w+) : .+")
FRACCIONES = ("vistas_compiladas", "referencias_validas", "cobertura_drivers", "menciones_resueltas",
              "elementos_huerfanos", "elementos_omitidos", "r9_tacticas_incompatibles", "r10_escenarios_incompletos")
COSTOS = ("llamadas", "correcciones", "tokens_entrada", "tokens_salida", "segundos")


def clave(nombre):
    return etiqueta(nombre).casefold()


def medir(carpeta, comando):
    info = leer(carpeta/"ejecucion.json")
    fila = {"caso": carpeta.name, "condicion": info.get("condicion", "registro-multiagente"), "estado": info["estado"],
            "semilla": info["semilla"], "temperatura": info.get("temperatura", 0),
            "llamadas": info.get("llamadas_registradas"), "correcciones": info.get("correcciones"),
            "tokens_entrada": info.get("prompt_tokens"), "tokens_salida": info.get("completion_tokens"),
            "segundos": info.get("segundos")}
    if not (carpeta/"registro.json").exists() or not (carpeta/"componentes.puml").exists():
        return fila
    r = leer(carpeta/"registro.json")
    D = [x["id"] for x in r["drivers"]]
    S = [x["id"] for x in r["escenarios"]]
    C = [x["id"] for x in r["decisiones"]]
    A = [x["id"] for x in r["elementos"]]
    fila["ids_duplicados"] = sum(len(g)-len(set(g)) for g in (D, S, C, A)) + sum(
        len(x.get("nombres_en_conflicto", [])) for x in r["elementos"])
    refs = [x["driver"] in D for x in r["escenarios"]]
    for d in r["decisiones"]:
        refs += [v in D for v in d["motivada_por"]] + [v in S for v in d["escenarios"]]
    for it in r["iteraciones"]:
        refs.append(it["objetivo"] == "SISTEMA" or it["objetivo"] in A)
    for e in r["elementos"]:
        refs += [v in C for v in e["implementa"]]
    fila["referencias_validas"] = [sum(refs), len(refs)]
    via = {e["id"]: e["driver"] for e in r["escenarios"]}
    cubiertos = {v for d in r["decisiones"] for v in [*d["motivada_por"], *(via.get(s) for s in d["escenarios"])]}
    priorizados = [x["id"] for x in r["drivers"] if x["priorizado"]]
    fila["cobertura_drivers"] = [sum(p in cubiertos for p in priorizados), len(priorizados)]
    justificados = {clave(e["nombre"]) for e in r["elementos"] if set(e["implementa"]) & set(C)}
    registrados = {clave(e["nombre"]) for e in r["elementos"]}
    compiladas, resueltas, menciones, visibles, en_componentes = 0, 0, 0, set(), set()
    for vista in ("componentes", "secuencia"):
        texto = (carpeta/f"{vista}.puml").read_text(encoding="utf-8")
        try:
            compilar_cache(texto, tuple(comando))
            compiladas += 1
        except Exception:
            pass
        nombres = {}
        for linea in texto.splitlines():
            m = DECL.fullmatch(linea.strip())
            if m:
                nombres[m.group(2)] = clave(m.group(1))
        for linea in texto.splitlines():
            linea = linea.strip()
            m = DECL.fullmatch(linea) or FLECHA.fullmatch(linea)
            if not m:
                continue
            alias = [m.group(2)] if linea.startswith(("component", "participant")) else list(m.groups())
            for a in alias:
                menciones += 1
                resueltas += nombres.get(a) in registrados
        visibles |= set(nombres.values())
        if vista == "componentes":
            en_componentes = set(nombres.values())
    fila["vistas_compiladas"] = [compiladas, 2]
    fila["menciones_resueltas"] = [resueltas, menciones]
    fila["elementos_huerfanos"] = [len(visibles - justificados), len(visibles)]
    fila["elementos_omitidos"] = [len(registrados - en_componentes), len(registrados)]
    con_atributo = [d for d in r["decisiones"] if atributos_relacionados(d, r["escenarios"])]
    fila["r9_tacticas_incompatibles"] = [sum(bool(revisar_r9(d, r["escenarios"])) for d in con_atributo), len(con_atributo)]
    fila["r10_escenarios_incompletos"] = [sum(bool(partes_faltantes(e)) for e in r["escenarios"]), len(r["escenarios"])]
    fila["drivers_priorizados"] = len(priorizados)
    fila["elementos"] = len(r["elementos"])
    fila["iteraciones"] = len(r["iteraciones"])
    return fila


@lru_cache(maxsize=512)
def compilar_cache(texto, comando):
    return compilar(texto, list(comando))


def agregar(filas):
    salida = {"ejecuciones": len(filas), "completadas": sum(f["estado"] in ("valido", "completado") for f in filas)}
    for k in FRACCIONES:
        pares = [f[k] for f in filas if f.get(k) and f[k][1]]
        salida[k] = {"numerador": sum(p[0] for p in pares), "denominador": sum(p[1] for p in pares),
                     "media_por_caso": statistics.mean(p[0]/p[1] for p in pares) if pares else None,
                     "desviacion_por_caso": statistics.stdev(p[0]/p[1] for p in pares) if len(pares) > 1 else None}
    for k in (*COSTOS, "ids_duplicados"):
        v = [f[k] for f in filas if f.get(k) is not None]
        salida[k] = {"total": sum(v), "media": statistics.mean(v) if v else None,
                     "desviacion": statistics.stdev(v) if len(v) > 1 else None}
    return salida


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("lotes", nargs="+", type=Path, help="Carpetas de lote; cada subcarpeta es una ejecución.")
    p.add_argument("--salida", type=Path, required=True)
    p.add_argument("--jar")
    a = p.parse_args()
    comando = compilador(a.jar)
    filas = [dict(medir(d.parent, comando), lote=str(lote)) for lote in a.lotes for d in sorted(lote.glob("*/ejecucion.json"))]
    if not filas:
        p.error("No se encontraron ejecuciones.")
    grupos = {}
    for f in filas:
        grupos.setdefault((f["condicion"], f["temperatura"]), []).append(f)
    resumen = {f"{c} (T={t})": agregar(g) for (c, t), g in sorted(grupos.items())}
    a.salida.parent.mkdir(parents=True, exist_ok=True)
    guardar(a.salida, {"por_condicion": resumen, "ejecuciones": filas})
    with a.salida.with_suffix(".csv").open("w", encoding="utf-8-sig", newline="") as fh:
        columnas = ["lote", "caso", "condicion", "temperatura", "semilla", "estado", *COSTOS, "ids_duplicados",
                    *[f"{k}_{s}" for k in FRACCIONES for s in ("num", "den")]]
        w = csv.DictWriter(fh, fieldnames=columnas, extrasaction="ignore")
        w.writeheader()
        for f in filas:
            fila = dict(f)
            for k in FRACCIONES:
                fila[k+"_num"], fila[k+"_den"] = f.get(k) or (None, None)
            w.writerow(fila)
    for nombre, g in resumen.items():
        print(nombre, {k: (g[k]["numerador"], g[k]["denominador"]) for k in FRACCIONES})


if __name__ == "__main__":
    main()
