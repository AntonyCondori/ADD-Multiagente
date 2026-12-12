"""Referencia experta de RQ1: soluciones publicadas en Cervantes y Kazman, 2.ª ed., caps. 8 y 9.

Cada nodo y enlace lleva las páginas impresas que lo sustentan. Reglas de extracción, fijadas antes de alinear:
 1. Drivers: solo los que aparecen en el requisito de entrada del caso.
 2. Escenarios: uno por cada atributo de calidad de ese requisito.
 3. Decisiones de las iteraciones 1 a 3 (Pasos 4 y 5) que el libro vincula con algún driver del caso. Concepto e
    instanciación de una misma decisión se unen. Se excluyen las que solo eligen producto, lenguaje o documentación.
 4. «motiva» se anota si la justificación o la tabla de avance del libro nombra el driver, o si es el caso de uso
    que esa iteración declara como objetivo. «justifica» replica los atributos de calidad de la decisión.
 5. Elementos: los de las vistas de componentes o despliegue, no los módulos internos.
"""
import hashlib, json
from pathlib import Path
AQUI = Path(__file__).resolve().parent

HOTEL = dict(caso="09-hotel-pricing", capitulo=8,
 drivers={
  "cambiar":("Cambiar los precios de un hotel y publicarlos","154, 158"),
  "consultar":("Consultar precios por la interfaz o la API","154, 158"),
  "hoteles":("Gestionar la información de los hoteles","154, 158"),
  "rendimiento":("Publicar todos los precios en menos de 100 ms","154"),
  "fiabilidad":("El 100 % de los cambios se publica y llega al sistema de canales","154"),
  "disponibilidad":("Consultas disponibles el 99,9 % del tiempo","154"),
  "escalabilidad":("Pasar de 100 000 a 1 000 000 de consultas diarias sin perder latencia","154"),
  "seguridad":("Validar credenciales y mostrar solo funciones autorizadas","155"),
  "navegador":("Acceso por navegador web","155"),
  "nube":("Identidad y recursos del proveedor de nube","157"),
  "rest":("Integración inicial por API REST","155"),
  "nativo":("Enfoque nativo de la nube","157")},
 calidad=["rendimiento","fiabilidad","disponibilidad","escalabilidad","seguridad"],
 elementos={
  "cliente":("Aplicación web cliente","163"), "pasarela":("Pasarela de API","163, 176"),
  "comando":("Microservicio de comandos: hoteles, tarifas y cálculo de precios","163"),
  "consulta":("Microservicio de consulta de precios","163"),
  "exportacion":("Microservicio que exporta los cambios al sistema de canales","163"),
  "eventos":("Bus de eventos de cambio de precio","163"),
  "identidad":("Servicio de identidad de usuarios","163, 176"),
  "bdcomando":("Base de datos relacional del lado de comandos","166, 176"),
  "bdconsulta":("Base de datos documental del lado de consulta","167, 176"),
  "orquestador":("Servicio de orquestación de contenedores","176, 183"),
  "balanceador":("Balanceador de carga","176"),
  "monitor":("Servicio de DNS y monitoreo que activa la réplica pasiva","183")},
 decisiones={
  "cqrs":("Separar comandos y consultas (CQRS) comunicados por eventos","160, 164",
    ["rendimiento","escalabilidad","disponibilidad","seguridad","cambiar","consultar"],["comando","consulta","eventos"]),
  "microservicios":("Implementar comandos y consultas como microservicios independientes","160, 164",
    ["escalabilidad","disponibilidad","seguridad"],["comando","consulta"]),
  "api-segura":("Autenticar, autorizar, limitar el acceso y cifrar en las API","160-161, 164",
    ["seguridad"],["pasarela","identidad"]),
  "cliente-rico":("Estructurar el cliente como aplicación web rica","160-161, 164",["navegador"],["cliente"]),
  "bus":("Usar un intermediario de mensajes duradero como bus de eventos","161, 164",
    ["fiabilidad","disponibilidad"],["eventos"]),
  "exportar":("Crear un microservicio que entregue los cambios al sistema de canales","161, 174, 181",
    ["cambiar","fiabilidad"],["exportacion"]),
  "servicio-api":("Estructurar los microservicios como servicios que exponen API","165-166",
    ["cambiar","consultar","rest"],["comando","consulta"]),
  "dominio":("Crear un modelo de dominio en el lado de comandos","165-166",["cambiar"],["comando"]),
  "relacional":("Usar base relacional para comandos","165-166",["cambiar"],["bdcomando"]),
  "documental":("Usar base no relacional para consultas","165, 167",["consultar"],["bdconsulta"]),
  "gestionados":("Usar servicios gestionados del proveedor de nube","164, 167-168, 179",["nativo","nube"],
    ["orquestador","bdcomando","bdconsulta","eventos"]),
  "replicar":("Replicar el servicio de consulta y balancear la carga","180, 183",
    ["rendimiento","escalabilidad"],["consulta","balanceador"]),
  "reiniciar":("Reiniciar automáticamente los contenedores que fallan","180, 183-184",["disponibilidad"],["orquestador"]),
  "pasiva":("Mantener una réplica pasiva en otra zona","180, 183-184",["disponibilidad"],["monitor"]),
  "reintento":("Conservar en el bus los eventos no entregados y reintentar","180-181",["fiabilidad"],["exportacion","eventos"])})

GEMELOS = dict(caso="10-gemelos-digitales", capitulo=9,
 drivers={
  "monitoreo":("Ver datos de equipos en tiempo real e históricos","194, 196"),
  "inspeccion":("Controlar la calidad con sensores y alertar anomalías","194, 196"),
  "mantenimiento":("Predecir fallos y diagnosticarlos con realidad extendida","194, 196"),
  "disponibilidad":("Funciones críticas al 100 % sin nube ni red; datos en planta 8 horas","194"),
  "seguridad":("Rechazar, registrar y avisar accesos no autorizados","194"),
  "caudal":("Procesar 100 000 datos por segundo en 1 segundo","194"),
  "latencia":("Resultado de la inspección visual en menos de 5 segundos","195"),
  "dispositivos":("Agregar dispositivos sin interrumpir la operación","195"),
  "aplicaciones":("Crear aplicaciones sin cambiar los componentes principales","195"),
  "nube":("Usar la nube que la empresa ya tiene","195"),
  "nativo":("Enfoque nativo de la nube y servicios gestionados","195"),
  "costo":("Servicios de costo bajo y predecible","195"),
  "nist":("Ciberseguridad para IoT del NIST","195")},
 calidad=["disponibilidad","seguridad","caudal","latencia","dispositivos","aplicaciones"],
 elementos={
  "apps":("Aplicaciones de planta y de nube","200-201"), "acceso-planta":("Control de acceso en planta","200"),
  "acceso-central":("Control de acceso centralizado","201"),
  "control":("Control y automatización en planta","200"),
  "datos-planta":("Almacén y análisis de datos en planta","200"),
  "inferencia":("Modelos e inferencia en planta","200"),
  "entrada":("Conexión de entrada y salida con los dispositivos","200, 210"),
  "gestion":("Gestión de dispositivos","201"),
  "mensajes":("Intermediario de mensajes entre planta y nube","201, 210, 217"),
  "plataforma-datos":("Plataforma de datos en la nube","201"),
  "tablero":("Tablero de visualización","201, 218"),
  "plataforma-ia":("Plataforma de IA para entrenar y desplegar modelos","201, 219"),
  "modelos":("Modelos de IA entrenados","201"),
  "camara":("Cámara inteligente que ejecuta el modelo de visión","208"),
  "app-calidad":("Aplicación de inspección de calidad con alertas","211"),
  "normalizador":("Normalización de datos de los dispositivos","210"),
  "flujos":("Gestor de flujos de datos entre componentes","210"),
  "modelo-gemelo":("Modelo de objetos de los gemelos digitales","210"),
  "flujo-continuo":("Servicio de procesamiento continuo de datos","218"),
  "repo-reciente":("Repositorio de datos casi en tiempo real","218"),
  "repo-historico":("Repositorio de datos históricos","219"),
  "jerarquia":("Servicio de jerarquía de activos","219"),
  "asistente":("Asistente de IA para mantenimiento","220")},
 decisiones={
  "gestionados":("Usar servicios gestionados en la nube pública existente","197, 202",["nube","nativo"],[]),
  "borde":("Procesar en la planta (cómputo en el borde)","197, 202",
    ["inspeccion","monitoreo","disponibilidad","latencia"],["datos-planta","inferencia","control","entrada"]),
  "capacidades":("Derivar los elementos de planta y nube de un modelo de capacidades","198-199, 201-202",
    ["monitoreo","inspeccion","mantenimiento","seguridad","aplicaciones"],
    ["apps","acceso-planta","acceso-central","gestion","mensajes","plataforma-datos","tablero","plataforma-ia","modelos"]),
  "vision":("Ejecutar la visión por computador en planta con una cámara inteligente","205, 208, 211-212",
    ["inspeccion","latencia"],["camara","app-calidad"]),
  "plataforma-borde":("Adoptar una plataforma de borde con conectores, flujos y aplicaciones","206-208, 211-212",
    ["seguridad","dispositivos","aplicaciones"],["entrada","normalizador","flujos","modelo-gemelo"]),
  "colas":("Usar colas de mensajes entre planta y nube","216-217",["monitoreo"],["mensajes"]),
  "continuo":("Procesar los datos de forma continua, registro por registro","216, 218",
    ["monitoreo","inspeccion","seguridad"],["flujo-continuo"]),
  "separar":("Separar los datos recientes de los históricos","216, 218-219, 223",
    ["monitoreo","inspeccion","mantenimiento","caudal"],["repo-reciente","repo-historico"]),
  "tecnologias":("Usar tecnologías distintas en planta y en nube","217, 219",
    ["nativo","dispositivos","inspeccion","mantenimiento"],["jerarquia","plataforma-ia"]),
  "visualizacion":("Crear un servicio de visualización gestionado","218",["monitoreo","nube","nativo"],["tablero"]),
  "copiloto":("Dar a mantenimiento un asistente de IA sobre la documentación","220",["mantenimiento"],["asistente"])})

def construir(f):
    texto = (AQUI.parent/"casos"/f"{f['caso']}.txt").read_text(encoding="utf-8-sig").strip()
    nodos, paginas, enl = {}, {}, []
    def nodo(i, t, p): nodos[i], paginas[i] = t, p
    for k,(t,p) in f["drivers"].items(): nodo("DRV-"+k,t,p)
    for k in f["calidad"]:
        nodo("ESC-"+k,"Escenario: "+f["drivers"][k][0],f["drivers"][k][1]); enl.append(["DRV-"+k,"formaliza_en","ESC-"+k])
    for k,(t,p) in f["elementos"].items(): nodo("ELM-"+k,t,p)
    for k,(t,p,ds,es) in f["decisiones"].items():
        nodo("DEC-"+k,t,p)
        enl += [["DRV-"+d,"motiva","DEC-"+k] for d in ds]
        enl += [["ESC-"+d,"justifica","DEC-"+k] for d in ds if d in f["calidad"]]
        enl += [["DEC-"+k,"implementada_en","ELM-"+e] for e in es]
    return {"caso":f["caso"],"fuente":f"Cervantes y Kazman, Designing Software Architectures, 2.ª ed., cap. {f['capitulo']}",
            "sha256_requisitos":hashlib.sha256(texto.encode()).hexdigest(),
            "nodos":nodos,"paginas":paginas,"enlaces":enl}

if __name__ == "__main__":
    import sys; sys.path.insert(0,str(AQUI.parent))
    from revision import referencia
    for f in (HOTEL,GEMELOS):
        r = construir(f); referencia(r)
        usados = {x for a,_,b in r["enlaces"] for x in (a,b)}
        (AQUI/"libro"/f"{f['caso']}.json").write_text(json.dumps(r,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
        print(f["caso"],{p:sum(n.startswith(p) for n in r["nodos"]) for p in ("DRV","ESC","DEC","ELM")},len(r["enlaces"]),
              "sin enlace:",sorted(set(r["nodos"])-usados))
