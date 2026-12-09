"""Condiciones de comparación para aislar el efecto del registro (revisión B-C2, B-M5).

sin-registro   Los mismos roles y el mismo modelo, pero sin registro compartido. Cada agente
               recibe los requisitos y la conversación previa (las respuestas de los agentes
               anteriores), asigna sus propios identificadores y nombra libremente los elementos,
               como en los flujos conversacionales. Solo se valida la forma del JSON.
agente-unico   Un solo agente, con un único prompt, produce todo el diseño en una llamada. Python
               asigna los identificadores, aplica el mismo registro y el mismo verificador R1–R10,
               y devuelve los hallazgos al agente hasta agotar las correcciones.

Ambas guardan los mismos archivos que la condición principal para medirlas con comparar.py.
"""
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import platform
import subprocess
import time

from .auditoria import auditar, compilador
from .contratos import NOMBRE, PARTES, TIPOS, cadena, contrato, lista, objeto, validar
from .diseno import aplicar, construir_vistas, enlaces, etiqueta, nuevo
from .modelo import TEMPERATURA_CORRECCION, Modelo, guardar, huella
from .tacticas import ATRIBUTOS, TACTICAS

ID = {"type": "string", "minLength": 1, "maxLength": 40}
RELACION = objeto(origen=cadena(), destino=cadena(), mensaje=cadena())

PROMPTS_LIBRES = {
    "analista": "Extrae la función principal que realiza el usuario y cada objetivo de calidad y restricción explícitos. "
                "Un driver por necesidad distinta. Prioriza los que afectan al diseño. Asigna a cada driver un identificador DRV-n.",
    "calidad": "Lee la conversación. Formaliza un escenario de seis partes por cada driver de calidad, con identificador ESC-n, "
               "y cita el identificador del driver que formaliza. Clasifica su atributo y completa las seis partes.",
    "decisiones": "Lee la conversación. Ejecuta UNA iteración ADD. Primera: descompón SISTEMA en 2 o 3 elementos. Posteriores: "
                  "refina un elemento existente con 1 o 2 elementos internos nuevos. Da a la decisión un identificador DEC-n y a cada "
                  "elemento nuevo un identificador ELM-n y un nombre. Cita los drivers y escenarios que la justifican. En "
                  "tactica_catalogo elige la táctica del catálogo que aplicas. Cada nombre de elemento nuevo describe su responsabilidad en 2 a 5 palabras en español (por ejemplo, 'Índice de búsqueda'); nunca es un identificador como ELM-03.",
    "arquitecto": "Lee la conversación. Modela las dependencias entre los elementos diseñados y un flujo cronológico que realiza "
                  "el caso. Nombra cada elemento en origen y destino tal como se diseñó.",
}

PROMPT_UNICO = (
    "Eres el único agente de diseño. Aplica Attribute-Driven Design sobre los requisitos y devuelve todo el diseño en un JSON. "
    "1) drivers: función principal, objetivos de calidad y restricciones; prioriza los que afectan al diseño. "
    "2) escenarios: uno de seis partes por cada driver de calidad, citando su driver. "
    "3) iteraciones: {n} iteraciones ADD; la primera descompone SISTEMA en 2 o 3 elementos y cada siguiente refina un elemento "
    "existente (objetivo = su nombre) con 1 o 2 elementos internos nuevos; cada iteración tiene una táctica, alternativa y "
    "trade-off, y en tactica_catalogo la táctica del catálogo cuyo atributo coincide con sus escenarios. "
    "4) componentes y secuencia: dependencias y flujo cronológico entre elementos, nombrados exactamente como se crearon. "
    "Los identificadores se asignan por posición: el primer driver es DRV-01, el segundo DRV-02; el primer escenario ESC-01. "
    "Cubre todos los drivers priorizados. Usa nombres breves y únicos. Cada nombre de elemento nuevo describe su responsabilidad en 2 a 5 palabras en español (por ejemplo, 'Índice de búsqueda'); nunca es un identificador como ELM-03."
)


def _contrato_libre(rol):
    if rol == "analista":
        return objeto(drivers=lista(objeto(id=ID, tipo=cadena(TIPOS), texto=cadena(), priorizado={"type": "boolean"}), 1, 12))
    if rol == "calidad":
        esc = objeto(id=ID, driver=ID, atributo=cadena(ATRIBUTOS), **{p: cadena() for p in PARTES})
        return objeto(escenarios=lista(esc, 0, 12))
    if rol == "decisiones":
        elemento = objeto(id=ID, nombre=NOMBRE)
        return objeto(id=ID, objetivo=ID, motivada_por=lista(ID, 1, 12), escenarios=lista(ID, 0, 12),
                      contexto=cadena(), tactica=cadena(), tactica_catalogo=cadena(TACTICAS),
                      alternativa=cadena(), consecuencias=cadena(), nuevos_elementos=lista(elemento, 1, 3))
    return objeto(componentes=lista(RELACION, 1, 10), secuencia=lista(RELACION, 1, 12))


def _contrato_unico(iteraciones):
    driver = objeto(tipo=cadena(TIPOS), texto=cadena(), priorizado={"type": "boolean"})
    esc = objeto(driver=ID, atributo=cadena(ATRIBUTOS), **{p: cadena() for p in PARTES})
    it = objeto(objetivo=cadena(), motivada_por=lista(ID, 1, 12), escenarios=lista(ID, 0, 12),
                contexto=cadena(), tactica=cadena(), tactica_catalogo=cadena(TACTICAS),
                alternativa=cadena(), consecuencias=cadena(), nuevos_elementos=lista(NOMBRE, 1, 3))
    return objeto(drivers=lista(driver, 1, 12), escenarios=lista(esc, 0, 12),
                  iteraciones=lista(it, iteraciones, iteraciones),
                  componentes=lista(RELACION, 1, 10), secuencia=lista(RELACION, 1, 12))


def vistas_por_nombre(propuesta):
    """PlantUML a partir de relaciones nombradas: un alias por nombre distinto, sin consultar registro."""
    vistas = {}
    for vista, relaciones in propuesta.items():
        tipo = "component" if vista == "componentes" else "participant"
        alias, lineas = {}, ["@startuml"]
        for a in relaciones:
            for k in ("origen", "destino"):
                nombre = etiqueta(a[k])
                if nombre and nombre not in alias:
                    alias[nombre] = f"P_{len(alias)+1:02}"
                    lineas.append(f'{tipo} "{nombre}" as {alias[nombre]}')
        for a in relaciones:
            o, d, m = etiqueta(a["origen"]), etiqueta(a["destino"]), etiqueta(a["mensaje"])
            if o and d and m:
                lineas.append(f"{alias[o]} -> {alias[d]} : {m}")
        vistas[vista] = "\n".join([*lineas, "@enduml", ""])
    return vistas


def _registro_libre(salidas):
    """Reconstruye, sin corregir nada, el diseño que declararon los agentes con sus propios IDs."""
    r = nuevo()
    r["drivers"] = salidas["analista"]["drivers"]
    r["escenarios"] = salidas["calidad"]["escenarios"]
    elementos = {}
    for n, d in enumerate(salidas["decisiones"], 1):
        datos = {k: v for k, v in d.items() if k != "nuevos_elementos"}
        datos["drivers_directos"] = list(d["motivada_por"])
        r["decisiones"].append(datos)
        for e in d["nuevos_elementos"]:
            fila = elementos.setdefault(e["id"], {"id": e["id"], "nombre": e["nombre"], "implementa": [], "padre": d["objetivo"]})
            if fila["nombre"] != e["nombre"]:
                fila.setdefault("nombres_en_conflicto", []).append(e["nombre"])
            fila["implementa"].append(d["id"])
        r["iteraciones"].append({"numero": n, "objetivo": d["objetivo"], "decision": d["id"],
                                 "creados": [e["id"] for e in d["nuevos_elementos"]], "reutilizados": []})
    r["elementos"] = list(elementos.values())
    return r


def _inicio(entrada, destino, condicion, modelo, semilla, iteraciones, reintentos, jar, temperatura):
    texto = Path(entrada).read_text(encoding="utf-8-sig").strip()
    comando = compilador(jar)
    version = subprocess.run([*comando, "-version"], capture_output=True, timeout=30).stdout.decode(errors="replace").splitlines()[0]
    destino = Path(destino)
    destino.mkdir(parents=True, exist_ok=False)
    (destino/"requisitos.txt").write_text(texto+"\n", encoding="utf-8")
    info = {"estado": "en curso", "modo": "inferencia", "condicion": condicion,
            "inicio_utc": datetime.now(timezone.utc).isoformat(), "python": platform.python_version(),
            "modelo": modelo, "semilla": semilla, "temperatura": temperatura,
            "temperatura_correccion": max(temperatura, TEMPERATURA_CORRECCION), "plantuml": version,
            "iteraciones_ADD": iteraciones, "max_correcciones_por_artefacto": reintentos,
            "sha256_requisitos": hashlib.sha256(texto.encode()).hexdigest(),
            "huella_software": huella({p.name: p.read_text(encoding="utf-8") for p in sorted(Path(__file__).parent.glob("*.py"))})}
    guardar(destino/"ejecucion.json", info)
    return texto, comando, destino, info


def _cierre(info, destino, agente, hist, inicio):
    info["segundos"] = round(time.monotonic()-inicio, 3)
    info["llamadas_registradas"] = len(agente.eventos)
    info["correcciones"] = sum(e["intento"] > 1 for e in hist)
    for nombre in ("prompt_tokens", "completion_tokens"):
        usos = [e["uso"].get(nombre) for e in agente.eventos]
        info[nombre] = sum(usos) if usos and all(isinstance(n, int) for n in usos) else None
    guardar(destino/"ejecucion.json", info)


def ejecutar_sin_registro(entrada, destino, modelo, url, semilla=7, iteraciones=2, reintentos=3, jar=None, temperatura=0.0):
    texto, comando, destino, info = _inicio(entrada, destino, "sin-registro", modelo, semilla, iteraciones, reintentos, jar, temperatura)
    inicio, hist, conversacion, salidas = time.monotonic(), [], [], {"decisiones": []}
    agente = Modelo(url, modelo, semilla, temperatura=temperatura)
    try:
        for etapa, rol in enumerate(["analista", "calidad", *(["decisiones"]*iteraciones), "arquitecto"], 1):
            esquema = _contrato_libre(rol)
            contexto = {"requisitos": texto, "conversacion": conversacion}
            for intento in range(reintentos+1):
                t = None if intento == 0 else max(temperatura, TEMPERATURA_CORRECCION)
                raw = agente.llamar(rol, contexto, esquema, PROMPTS_LIBRES[rol], temperatura=t)
                evento = {"etapa": etapa, "rol": rol, "intento": intento+1}
                try:
                    respuesta = json.loads(raw)
                    validar(respuesta, esquema)  # Solo forma: sin registro no hay referencias que comprobar.
                    evento["estado"] = "aceptado"
                except (ValueError, TypeError) as exc:
                    evento.update(estado="rechazado", error=str(exc))
                    contexto["correccion"] = {"respuesta_previa": raw, "error_de_formato": str(exc)}
                hist.append(evento)
                guardar(destino/"historial.json", hist)
                guardar(destino/"respuestas.json", agente.eventos)
                if evento["estado"] == "aceptado":
                    break
                if intento == reintentos:
                    raise RuntimeError(f"{rol}: agotó las correcciones de formato. {evento['error']}")
            conversacion.append({"agente": rol, "mensaje": raw})
            if rol == "decisiones":
                salidas["decisiones"].append(respuesta)
            else:
                salidas[rol] = respuesta
        r = _registro_libre(salidas)
        guardar(destino/"registro.json", r)
        vistas = vistas_por_nombre(salidas["arquitecto"])
        for nombre, contenido in vistas.items():
            (destino/(nombre+".puml")).write_text(contenido, encoding="utf-8")
        info["estado"] = "completado"
    except Exception as exc:
        info.update(estado="fallido", error=str(exc))
        raise
    finally:
        _cierre(info, destino, agente, hist, inicio)
    return info


def _revisar_citas(escenarios, drivers):
    """Mismo diagnóstico explícito que recibe la condición con registro cuando los escenarios no cubren los drivers."""
    calidad = [d for d in drivers if d["tipo"] == "calidad"]
    esperados = {d["id"] for d in calidad}
    citados = [x["driver"] for x in escenarios]
    if set(citados) == esperados and len(citados) == len(esperados):
        return
    lista_calidad = "; ".join(f"{d['id']} ({d['texto']})" for d in calidad) or "ninguno"
    ajenos = sorted({c for c in citados if c not in esperados})
    faltan = [d["id"] for d in calidad if d["id"] not in citados]
    repetidos = sorted({c for c in citados if c in esperados and citados.count(c) > 1})
    detalle = []
    if faltan:
        detalle.append(f"falta el escenario de {', '.join(faltan)}")
    if repetidos:
        detalle.append(f"hay más de un escenario para {', '.join(repetidos)}")
    if ajenos:
        detalle.append(f"{', '.join(repr(c) for c in ajenos)} no es el identificador de un driver de calidad")
    raise ValueError("Cada driver de calidad requiere exactamente un escenario que lo cite por su identificador; "
                     f"los drivers de calidad son: {lista_calidad}; {'; '.join(detalle)}.")


def _aplicar_unico(respuesta, iteraciones):
    """Lleva la respuesta única al registro con las mismas reglas de aceptación del flujo principal."""
    r = nuevo()
    pasos = [("analista", {"drivers": respuesta["drivers"]}),
             ("calidad", {"escenarios": respuesta["escenarios"]})]
    for rol, parcial in pasos:
        if rol == "calidad":
            _revisar_citas(parcial["escenarios"], r["drivers"])
        validar(parcial, contrato(rol, r))
        r = aplicar(rol, parcial, r, False)
    for n, it in enumerate(respuesta["iteraciones"], 1):
        nombres = {etiqueta(e["nombre"]).casefold(): e["id"] for e in r["elementos"]}
        objetivo = it["objetivo"].strip()
        if objetivo.upper() != "SISTEMA" and etiqueta(objetivo).casefold() not in nombres:
            existentes = ", ".join(f"'{e['nombre']}'" for e in r["elementos"]) or "ninguno"
            raise ValueError(f"iteraciones[{n-1}].objetivo: '{objetivo}' no es un elemento creado en una iteración "
                             f"anterior; usa SISTEMA o uno de: {existentes}.")
        it = dict(it, objetivo="SISTEMA" if objetivo.upper() == "SISTEMA" else nombres.get(etiqueta(objetivo).casefold(), objetivo))
        validar(it, contrato("decisiones", r))
        r = aplicar("decisiones", it, r, n == iteraciones)
    nombres = {etiqueta(e["nombre"]).casefold(): e["id"] for e in r["elementos"]}
    propuesta = {}
    for vista in ("componentes", "secuencia"):
        propuesta[vista] = []
        for a in respuesta[vista]:
            ids = [nombres.get(etiqueta(a[k]).casefold()) for k in ("origen", "destino")]
            if None in ids:
                raise ValueError(f"R5 {vista}: {a['origen']!r} o {a['destino']!r} no es un elemento creado en las iteraciones.")
            propuesta[vista].append({"origen": ids[0], "destino": ids[1], "mensaje": a["mensaje"]})
    validar(propuesta, contrato("arquitecto", r))
    return r, propuesta


def ejecutar_agente_unico(entrada, destino, modelo, url, semilla=7, iteraciones=2, reintentos=3, jar=None, temperatura=0.0):
    texto, comando, destino, info = _inicio(entrada, destino, "agente-unico", modelo, semilla, iteraciones, reintentos, jar, temperatura)
    inicio, hist = time.monotonic(), []
    agente = Modelo(url, modelo, semilla, temperatura=temperatura, max_tokens=3072)
    esquema = _contrato_unico(iteraciones)
    contexto = {"requisitos": texto}
    try:
        for intento in range(reintentos+1):
            t = None if intento == 0 else max(temperatura, TEMPERATURA_CORRECCION)
            raw = agente.llamar("unico", contexto, esquema, PROMPT_UNICO.format(n=iteraciones), temperatura=t)
            evento = {"etapa": 1, "rol": "unico", "intento": intento+1}
            try:
                respuesta = json.loads(raw)
                validar(respuesta, esquema)
                r, propuesta = _aplicar_unico(respuesta, iteraciones)
                vistas = construir_vistas(r, propuesta)
                errores, metricas, svg = auditar(r, vistas, comando)
                info["metricas"] = metricas
                if errores:
                    raise ValueError(" | ".join(errores))
                evento["estado"] = "aceptado"
            except (ValueError, TypeError, KeyError) as exc:
                evento.update(estado="rechazado", error=str(exc))
                contexto["correccion"] = {"respuesta_previa": raw, "error_del_verificador": str(exc)}
            hist.append(evento)
            guardar(destino/"historial.json", hist)
            guardar(destino/"respuestas.json", agente.eventos)
            if evento["estado"] == "aceptado":
                break
            if intento == reintentos:
                raise RuntimeError(f"unico: agotó las correcciones. {evento['error']}")
        guardar(destino/"registro.json", r)
        for nombre, contenido in vistas.items():
            (destino/(nombre+".puml")).write_text(contenido, encoding="utf-8")
            (destino/(nombre+".svg")).write_bytes(svg[nombre])
        with (destino/"trazabilidad.csv").open("w", encoding="utf-8-sig", newline="") as f:
            f.write("origen,relacion,destino\n" + "".join(",".join(e)+"\n" for e in sorted(enlaces(r))))
        info["estado"] = "valido"
    except Exception as exc:
        info.update(estado="fallido", error=str(exc))
        raise
    finally:
        _cierre(info, destino, agente, hist, inicio)
    return info
