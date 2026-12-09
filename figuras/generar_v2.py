"""Genera las figuras de resultados v2 a partir de un lote ya medido.

Uso (PLANTUML_JAR configurado y matplotlib disponible):
  python figuras/generar_v2.py --diseno evidencia-v2/registro-T0-s7/02-reservas --comparacion informe/v2/comparacion.csv

Produce:
  fig4-vistas-*.png   vistas de componentes y secuencia generadas para un caso
  fig5-r4.png/.puml   demostración de R4: se retira un enlace decisión→elemento, la vista compila y solo el verificador lo señala
  fig6-condiciones.png comparación con registro frente a sin registro (todas las ejecuciones, T = 0 y T = 0,7)
"""
import argparse
import copy
import csv
import json
import os
from pathlib import Path
import subprocess
import sys

BASE = Path(__file__).resolve().parent
sys.path.insert(0, str(BASE.parent))
from marco.auditoria import auditar, compilador  # noqa: E402

AZUL, NARANJA, TEXTO, SECUNDARIO = "#257de0", "#f47230", "#191919", "#666666"


def vertical(texto):
    """Solo para imprimir: las dependencias de componentes se dibujan de arriba abajo; el contenido no cambia."""
    if "component " not in texto:
        return texto
    return chr(10).join(l.replace(" -> ", " --> ", 1) if " -> " in l else l for l in texto.splitlines())


def png(texto, destino, comando):
    p = subprocess.run([*comando, "-charset", "UTF-8", "-tpng", "-Sdpi=200", "-pipe"], input=vertical(texto).encode(),
                       capture_output=True, timeout=120, env={**os.environ, "PLANTUML_LIMIT_SIZE": "16384"})
    if p.returncode:
        raise RuntimeError(p.stderr.decode(errors="replace"))
    destino.write_bytes(p.stdout)


def figura4(diseno, comando):
    for vista in ("componentes", "secuencia"):
        png((diseno/f"{vista}.puml").read_text(encoding="utf-8"), BASE/f"fig4-vistas-{vista}.png", comando)


def figura5(diseno, comando):
    r = json.loads((diseno/"registro.json").read_text(encoding="utf-8"))
    vistas = {v: (diseno/f"{v}.puml").read_text(encoding="utf-8") for v in ("componentes", "secuencia")}
    errores_antes, _, _ = auditar(r, vistas, comando)
    alterado = copy.deepcopy(r)
    victima = alterado["elementos"][-1]
    victima["implementa"] = []
    errores, _, _ = auditar(alterado, vistas, comando)
    alias = victima["id"].replace("-", "_")
    resaltada = vistas["componentes"].replace(f'as {alias}\n', f'as {alias} #FFD9D9\n')
    hallazgos = "\n".join(errores) or "sin hallazgos"
    resaltada = resaltada.replace("@enduml", f'note bottom of {alias}\n<b>Verificador</b>\n{hallazgos}\nend note\n@enduml')
    (BASE/"fig5-r4.puml").write_text(resaltada, encoding="utf-8")
    png(resaltada, BASE/"fig5-r4.png", comando)
    return {"errores_original": errores_antes, "elemento_alterado": victima["id"], "errores_alterado": errores}


def figura6(comparacion):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    filas = list(csv.DictReader(open(comparacion, encoding="utf-8-sig")))
    condiciones = [("registro-multiagente", "Con registro"), ("sin-registro", "Sin registro")]
    paneles = [("Integridad (más alto es mejor)", [("referencias_validas", "Referencias válidas"),
                                                   ("menciones_resueltas", "Menciones resueltas en vistas"),
                                                   ("cobertura_drivers", "Drivers priorizados cubiertos")]),
               ("Defectos (más bajo es mejor)", [("elementos_huerfanos", "Elementos huérfanos"),
                                                 ("elementos_omitidos", "Elementos omitidos en vistas")])]

    def tasa(cond, m):
        rs = [f for f in filas if f["condicion"] == cond and f[m+"_den"]]
        n, d = sum(int(f[m+"_num"]) for f in rs), sum(int(f[m+"_den"]) for f in rs)
        return 100*n/d, n, d

    plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 8, "text.color": TEXTO,
                         "axes.labelcolor": SECUNDARIO, "xtick.color": SECUNDARIO, "ytick.color": TEXTO})
    fig, ejes = plt.subplots(2, 1, figsize=(3.5, 3.9), gridspec_kw={"height_ratios": [3, 2]}, sharex=True)
    alto = 0.36
    for eje, (titulo, metricas) in zip(ejes, paneles):
        for i, (m, etiqueta) in enumerate(metricas):
            for j, (cond, nombre) in enumerate(condiciones):
                valor, n, d = tasa(cond, m)
                y = i + (j - 0.5) * (alto + 0.04)
                eje.barh(y, valor, height=alto, color=[AZUL, NARANJA][j], hatch=[None, "////"][j],
                         edgecolor="white", linewidth=0.5, label=nombre if i == 0 else None)
                eje.text(valor + 1.5, y, f"{valor:.0f} % ({n}/{d})", va="center", fontsize=6, color=TEXTO)
        eje.set_yticks(range(len(metricas)), [e for _, e in metricas])
        eje.invert_yaxis()
        eje.set_title(titulo, fontsize=8, loc="left", color=TEXTO)
        eje.set_xlim(0, 160)
        eje.set_xticks([0, 25, 50, 75, 100])
        eje.grid(axis="x", color="#e6e6e6", linewidth=0.5)
        eje.set_axisbelow(True)
        for lado in ("top", "right", "left"):
            eje.spines[lado].set_visible(False)
        eje.spines["bottom"].set_color("#cccccc")
        eje.tick_params(axis="y", length=0)
    ejes[-1].set_xlabel("% sobre las ejecuciones con T = 0 y T = 0,7")
    manejadores, nombres = ejes[0].get_legend_handles_labels()
    fig.legend(manejadores, nombres, loc="upper center", ncol=2, fontsize=7, frameon=False)
    fig.tight_layout(rect=(0, 0, 1, 0.95))
    fig.savefig(BASE/"fig6-condiciones.png", dpi=300, bbox_inches="tight")
    fig.savefig(BASE/"fig6-condiciones.svg", bbox_inches="tight")


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--diseno", type=Path, required=True)
    p.add_argument("--comparacion", type=Path, required=True)
    p.add_argument("--jar", default=os.getenv("PLANTUML_JAR"))
    a = p.parse_args()
    comando = compilador(a.jar)
    figura4(a.diseno, comando)
    demo = figura5(a.diseno, comando)
    figura6(a.comparacion)
    (BASE/"fig5-r4.json").write_text(json.dumps(demo, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps(demo, ensure_ascii=False))


if __name__ == "__main__":
    main()
