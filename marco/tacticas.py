"""Catálogo de tácticas por atributo de calidad (Bass, Clements y Kazman, 4.ª ed., caps. 4–15).

R9 compara el atributo de la táctica que declara cada decisión con el atributo de los
escenarios que la justifican. Es una comprobación semántica gruesa: detecta, por ejemplo,
una táctica de rendimiento usada para atender un escenario de seguridad, pero no si la
táctica elegida es la mejor dentro del atributo correcto.
"""

NINGUNA = "ninguna: decisión funcional sin táctica de calidad"

CATALOGO = {
    "disponibilidad": [
        "detectar fallos con latido o ping", "monitorizar componentes", "votación entre réplicas",
        "redundancia activa", "redundancia pasiva", "reintento", "reversión a estado seguro",
        "degradación controlada", "transacciones", "resincronización de estado",
    ],
    "rendimiento": [
        "limitar la tasa de eventos", "priorizar eventos", "reducir la carga computacional",
        "aumentar recursos", "concurrencia", "réplicas de cómputo", "caché o réplicas de datos",
        "limitar colas", "planificación de recursos",
    ],
    "seguridad": [
        "detectar intrusiones", "verificar la integridad de mensajes", "autenticar actores",
        "autorizar actores", "limitar el acceso", "cifrar datos", "separar entidades",
        "validar la entrada", "revocar el acceso", "pista de auditoría",
    ],
    "modificabilidad": [
        "dividir módulos", "redistribuir responsabilidades", "encapsular", "usar un intermediario",
        "abstraer servicios comunes", "restringir dependencias", "parametrizar o configurar",
        "publicación y suscripción",
    ],
    "usabilidad": [
        "cancelar o deshacer", "pausar y reanudar", "agregar operaciones", "mantener un modelo de tarea",
        "mantener un modelo de usuario", "mantener un modelo del sistema",
    ],
    "capacidad de prueba": [
        "interfaces especializadas de prueba", "registrar y reproducir", "abstraer fuentes de datos",
        "entorno aislado", "aserciones ejecutables", "limitar la complejidad",
    ],
    "interoperabilidad": [
        "descubrir servicios", "orquestar servicios", "adaptar interfaces",
    ],
    "desplegabilidad": [
        "despliegue escalonado", "reversión del despliegue", "empaquetar dependencias",
    ],
    "eficiencia energética": [
        "monitorizar el consumo", "reducir el uso de recursos", "planificar por energía",
    ],
}

ATRIBUTOS = list(CATALOGO)
TACTICAS = [NINGUNA] + [f"{a}: {t}" for a, lista in CATALOGO.items() for t in lista]


def atributo_de(tactica):
    """Devuelve el atributo de una táctica del catálogo o None si es funcional."""
    if tactica == NINGUNA:
        return None
    atributo, _, nombre = tactica.partition(": ")
    if atributo not in CATALOGO or nombre not in CATALOGO[atributo]:
        raise ValueError(f"Táctica fuera del catálogo: {tactica!r}.")
    return atributo


def atributos_relacionados(decision, escenarios):
    """Atributos de los escenarios citados o que formalizan un driver de la decisión."""
    motivos = set(decision.get("motivada_por", []))
    citados = set(decision.get("escenarios", []))
    return {e["atributo"] for e in escenarios if e["id"] in citados or e["driver"] in motivos}


def revisar_r9(decision, escenarios):
    """Devuelve el hallazgo R9 de la decisión o None."""
    atributos = atributos_relacionados(decision, escenarios)
    try:
        propio = atributo_de(decision.get("tactica_catalogo", ""))
    except ValueError as exc:
        return f"R9 {decision['id']}: {exc}"
    if propio is None or not atributos:
        return None
    if propio not in atributos:
        return (f"R9 {decision['id']}: la táctica es de {propio}, pero sus escenarios "
                f"exigen {', '.join(sorted(atributos))}.")
    return None
