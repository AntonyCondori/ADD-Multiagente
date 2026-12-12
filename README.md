# ADD-Multiagente: trazabilidad verificable para diseños generados por agentes LLM

Cuando varios agentes basados en modelos de lenguaje (LLM) diseñan una arquitectura por etapas, se pierde el **porqué** de cada pieza: qué requisito motivó una decisión, qué componente la implementa y si algún requisito quedó sin atender. Este proyecto resuelve eso con un **registro de trazabilidad compartido**. Los agentes no escriben el diseño directamente: **proponen** cambios, un **verificador determinista** los revisa con reglas y solo entonces se guardan. Si una propuesta incumple una regla, vuelve al agente con el error concreto para que la corrija.

El método de diseño es *Attribute-Driven Design* (ADD) [Cervantes y Kazman]. El resultado de cada ejecución son registros de decisiones (ADR), una matriz de trazabilidad y dos diagramas PlantUML (componentes y secuencia) que compilan.

> Proyecto del curso de Construcción de Software, EPIS-UNSA, 2026-B. Autores: Antony Condori-Caira y Daniel Sencia-Ale.

---

## 1. Cómo funciona, en un minuto

![Marco multiagente con registro y verificador](figuras/fig1-marco.png)

1. **Analista** lee los requisitos y extrae los *drivers* (función principal, objetivos de calidad y restricciones).
2. **Calidad** convierte cada driver de calidad en un escenario de seis partes: fuente, estímulo, artefacto, entorno, respuesta y medida.
3. **Decisiones** ejecuta una iteración de ADD cada vez: elige una táctica, crea o refina elementos y dice qué drivers y escenarios la justifican.
4. **Arquitecto** propone las dependencias y el flujo entre elementos. Python genera los diagramas desde el registro.
5. **Verificador** (sin LLM) aplica las reglas R1–R10 y compila los diagramas. Si algo falla, devuelve el hallazgo al agente responsable (hasta 3 correcciones).

La clave es la división del trabajo. **El modelo decide** el contenido (drivers, tácticas, elementos, interacciones), mientras que **Python asigna los identificadores** (`DRV-01`, `DEC-02`, `ELM-03`…), guarda los nombres canónicos y escribe el PlantUML. Así un agente no puede inventar un ID ni rebautizar un componente a mitad del diseño.

### Ejemplo real (caso de reservas)

| Paso | Lo que quedó en el registro |
| --- | --- |
| Driver | `DRV-01`: confirmar una sola reserva cuando dos alumnos piden la última sala a la vez |
| Decisión | `DEC-02`: control de versiones para detectar conflictos de actualización |
| Elemento | `ELM-04`: detector de conflictos, que *implementa* `DEC-02` |

Si alguien borra el enlace entre `ELM-04` y `DEC-02`, los diagramas **siguen compilando**, pero el verificador responde `R4 ELM-04: elemento visible sin decisión`. Eso es lo que aporta el registro: detecta lo que un compilador no ve. Pruébalo con `python demo.py`.

---

## 2. Las reglas del verificador

| Regla | Qué comprueba | Ejemplo de hallazgo |
| --- | --- | --- |
| R1 Cobertura | Cada driver priorizado tiene una decisión | `R1 DRV-03: sin decisión.` |
| R2 Fundamentación | Cada decisión está motivada por un driver | `R2 DEC-01: carece de driver válido.` |
| R3 Realización | Cada decisión tiene un elemento que la implementa | `R3 DEC-02: decisión estructural sin elemento…` |
| R4 Justificación | Cada elemento visible implementa una decisión | `R4 ELM-04: elemento visible sin decisión.` |
| R5 Integridad referencial | Todo ID citado existe | `R5 ELM-01: implementa referencia DEC-09, que no existe.` |
| R6 Tipado | Cada enlace une los tipos correctos | `R6 ELM-01: implementa requiere DEC, recibió 'DRV-01'.` |
| R7 Nombres | Los diagramas usan el nombre canónico y los nombres describen el elemento | `R7: 'ELM-03' es un identificador, no un nombre.` |
| R8 Compilación | Cada vista usa la gramática admitida y PlantUML la compila | `R8 componentes: línea 4 fuera de la sintaxis admitida.` |
| **R9 Táctica–atributo** (nueva) | La táctica declarada pertenece al atributo de calidad de los escenarios que atiende (catálogo de Bass et al.) | `R9 DEC-01: la táctica es de rendimiento, pero sus escenarios exigen seguridad.` |
| **R10 Completitud** (nueva) | Cada escenario tiene sus seis partes | `R10 ESC-01: escenario incompleto, faltan medida.` |

R1–R8 son **estructurales**: garantizan que el diseño esté bien formado, no que sea bueno. R9 es una comprobación **semántica gruesa**: detecta que se use una táctica de rendimiento para un problema de seguridad, pero no si la táctica es la mejor dentro del atributo correcto. La corrección fina de cada enlace se mide con revisión humana (sección 6).

El modelo de datos del registro y el ciclo de vida de cada propuesta están en `figuras/fig2-clases.png` y `figuras/fig3-estados.png`.

---

## 3. Qué hay en cada carpeta

| Ruta | Contenido |
| --- | --- |
| `marco/` | El núcleo. `flujo.py` orquesta los agentes, `modelo.py` contiene las instrucciones y la conexión con el LLM, `contratos.py` el JSON que puede devolver cada agente, `diseno.py` convierte una propuesta aceptada en un incremento del registro, `auditoria.py` las reglas R1–R10, `tacticas.py` el catálogo táctica–atributo y `lineas_base.py` las condiciones de comparación. |
| `casos/` | Los requisitos de entrada (un `.txt` por caso). |
| `evidencia/` | El lote original del primer avance (v1). |
| `evidencia-v2/` | El lote v2 completo en GPU: 72 ejecuciones (9 módulos × 8 casos), su `lote.log` y `ENTORNO.txt`; `hotel-pricing/` y `gemelos-digitales/`, los dos casos con solución publicada; y `agente-unico-contexto-8192/`, la repetición del agente único con más contexto. |
| `referencias/` | Referencias de RQ1: `libro/` (soluciones publicadas, con páginas), `anotador1/` y `anotador2/` (diseños de los dos autores), `alineaciones.py` (equivalencias entre nodos) y `evaluar_rq1.py` (precisión, *recall*, F1 y κ). |
| `corridas/` | Ejecuciones de trabajo (no se versionan). |
| `informe/` | Resultados agregados (JSON, CSV y un informe HTML navegable). |
| `figuras/` | Fuentes PlantUML y PNG/SVG de las figuras del artículo. |
| `protocolo/` | Protocolo de validación y de revisión humana. |
| `tests/` | Pruebas automáticas (`python -m unittest discover -s tests`). |
| `terceros/` | Motor oficial de llama.cpp para Windows y su licencia. |

Cada ejecución deja en su carpeta: `requisitos.txt`, `registro.json` (el diseño completo con sus enlaces), `iteracion-NN.json` (una foto por iteración ADD), `componentes.puml/.svg`, `secuencia.puml/.svg`, `trazabilidad.csv`, `historial.json` (cada intento, rechazo y error), `respuestas.json` (lo que respondió el modelo) y `ejecucion.json` (configuración, tiempos, tokens y métricas).

---

## 4. Ponerlo en marcha

**Necesitas** Python 3.10 o posterior (solo la biblioteca estándar), Java y el JAR de PlantUML. Para generar diseños nuevos también necesitas el modelo Qwen3.5 4B (Q4_K_M). Para los gráficos del informe, `matplotlib`.

```powershell
git clone https://github.com/AntonyCondori/ADD-Multiagente.git
cd ADD-Multiagente
$env:PLANTUML_JAR = "D:\herramientas\plantuml\plantuml-1.2024.3.jar"   # o la ruta de tu JAR
```

**Solo mirar, sin instalar nada:** abre `informe/informe.html` en el navegador.

**Demostración en consola** (usa un diseño ya guardado y no llama al modelo):

```powershell
python demo.py
```

**Generar un diseño nuevo.** En una primera terminal arranca el modelo local y espera el mensaje de que el servidor escucha:

```powershell
ollama pull qwen3.5:4b-q4_K_M
python servidor.py
```

El lanzador comprueba el SHA-256 del motor y de los pesos y arranca llama.cpp en `127.0.0.1:8080`, con el modo de razonamiento apagado. En una segunda terminal:

```powershell
python ejecutar.py casos/02-reservas.txt corridas/mi-prueba --iteraciones 3
python auditar.py corridas/mi-prueba
```

Puedes escribir tus propios requisitos en español en un `.txt`. Usa siempre una carpeta de salida nueva. El código de salida 0 indica que el diseño pasó todas las reglas.

---

## 5. Experimentos

### Condiciones de comparación

Para saber si el registro **aporta algo**, y no solo si funciona, se comparan tres condiciones con los mismos casos, el mismo modelo y la misma semilla:

| Condición | `--condicion` | Qué cambia |
| --- | --- | --- |
| Propuesta | `registro` | Cinco roles, registro compartido y verificador con correcciones. |
| Sin registro | `sin-registro` | Los mismos roles, pero comparten solo la conversación: cada agente lee lo que dijeron los anteriores, inventa sus IDs y nombra libremente. Solo se valida la forma del JSON. |
| Agente único | `agente-unico` | Un solo agente con un único prompt genera todo el diseño en una llamada. Se le aplica el mismo registro y el mismo verificador. |

Las tres se miden igual con `comparar.py`: referencias válidas, menciones resueltas, elementos huérfanos y omitidos, tácticas incompatibles, escenarios incompletos, llamadas, tokens y tiempo.

### Repetir el lote completo

```powershell
# primera terminal: en GPU NVIDIA con la compilación CUDA de llama.cpp b12647 (en CPU, omite --gpu y --motor)
python servidor.py --slots 4 --contexto 5120 --gpu 99 --motor D:\herramientas\llama-cuda\llama-server.exe
# segunda terminal (Git Bash): unos 75 min en una GTX 1660 Ti; varias horas en CPU
PROCESOS=4 bash experimentos.sh                 # todos los módulos que falten
bash experimentos.sh registro-T07-s27           # o solo un módulo
python comparar.py corridas/v2/*-s* --salida informe/v2/comparacion.json
python campana.py corridas/v2/registro-T0-s7 informe/v2/campana-fallos.json
python consistencia.py corridas/v2/registro-T0-s7 informe/v2/consistencia.json
python evaluar.py corridas/v2/registro-T0-s7 informe/v2/lote
```

`experimentos.sh` trabaja **por módulos** (una condición, una temperatura y una semilla sobre los ocho casos). Salta los módulos que ya tienen carpeta y se detiene si el servidor no responde, para no registrar caídas como fallos del modelo. Corre las tres condiciones con temperatura 0 y semilla 7. Después repite la propuesta y la condición sin registro con temperatura 0.7 y semillas 7, 17 y 27, para medir la **variabilidad**: con temperatura 0 la semilla casi no influye.

### Campaña de fallos sembrados

`campana.py` toma diseños válidos, les introduce un error conocido en una copia en memoria y comprueba si el verificador lo **detecta** (la regla esperada) y lo **localiza** (el ID o la línea exactos).

| Fallo | Qué se siembra | Regla esperada |
| --- | --- | --- |
| F1 | Referencia a un ID inexistente | R5 |
| F2 | Enlace de tipo incorrecto | R6 |
| F3 | Driver priorizado sin decisión | R1 |
| F4 | Decisión sin driver | R2 |
| F5 | Decisión sin elemento | R3 |
| F6 | Elemento huérfano | R4 |
| F7 | Alias con nombre divergente | R7 |
| F8 | Sintaxis PlantUML corrupta | R8 |
| F9 | Dos elementos intercambian su justificación (bien formado pero erróneo) | ninguna: límite esperado |
| F10 | Táctica de otro atributo de calidad | R9 |
| F11 | Escenario al que le falta una parte | R10 |

F9 se incluye **a propósito** para mostrar lo que el mecanismo no puede ver sin juicio humano.

### Resultados

**Lote v1 (primer avance, 8 casos, 2 iteraciones, semilla 7).** El lote y la versión que lo produjo se conservan en [la revisión `033949c`](https://github.com/AntonyCondori/ADD-Multiagente/tree/033949c).

| Pregunta | Resultado |
| --- | --- |
| Estructura | 16/16 vistas compiladas, 11/11 drivers priorizados con decisión, 0/32 elementos huérfanos |
| Detección (F1–F8) | 64/64 detectados y localizados, 0/8 controles con falsa alarma, 0/8 F9 detectados (límite esperado) |
| Consistencia | 262/262 menciones con nombre canónico, 51/51 entidades estables, 0 reutilizaciones declaradas |
| Costo | 40 llamadas, 0 correcciones, 27 579 tokens de entrada y 9 387 de salida |

**Lote v2 (esta versión, GPU, 3 iteraciones ADD).** Datos en `evidencia-v2/` y `informe/v2/`; figuras con `python figuras/generar_v2.py --diseno evidencia-v2/registro-T0-s7/02-reservas --comparacion informe/v2/comparacion.csv`.

| Métrica | Registro T=0 | Sin registro T=0 | Agente único T=0 | Registro T=0.7 (3 semillas) | Sin registro T=0.7 (3 semillas) |
| --- | --- | --- | --- | --- | --- |
| Diseños válidos | 7/8 | 8/8 completados, sin verificar | 0/8 | 23/24 | 24/24 completados, sin verificar |
| Referencias válidas | 100 % (133/133) | 42.6 % (126/296) | — | 100 % (404/404) | 46.5 % (404/869) |
| Menciones resueltas en vistas | 100 % (318/318) | 54.7 % (129/236) | — | 100 % (1064/1064) | 38.7 % (328/847) |
| Elementos huérfanos | 0 % (0/41) | 55.6 % (30/54) | — | 0 % (0/139) | 64.6 % (117/181) |
| Tokens entrada / salida por caso | 8272 / 1591 | 11 135 / 2601 | 11 595 / 5823 | 7500 / 1574 | 10 640 / 2547 |

- **Campaña F1–F11** sobre los 30 diseños válidos: 290/290 fallos detectados y localizados, 0/30 controles con falsa alarma, F9 sin detectar en 30/30 (límite esperado).
- **Consistencia entre iteraciones:** TRN 1382/1382 y ES 454/454, con una reutilización declarada.
- **Bucle de corrección:** rechazó 28 de 184 artefactos (sobre todo por R9) y corrigió 26; las 2 ejecuciones restantes fallaron en vez de entregar un diseño inconsistente.
- **Agente único con 8192 tokens de contexto** (`evidencia-v2/agente-unico-contexto-8192/`): ninguna respuesta cortada y aun así 0/9 diseños válidos.
- **Caso con solución publicada** (`casos/09-hotel-pricing.txt`, resumido del cap. 8 de Cervantes y Kazman, 2024): con registro, 3/4 diseños válidos con 100 % de referencias válidas y 0 huérfanos; sin registro, 34 % de referencias válidas y 67 % de huérfanos. Frente al libro, los diseños cubren solo 1–2 de sus 3 familias de tácticas: el registro garantiza la trazabilidad, no la calidad del diseño. Detalle en [informe/v2/hotel-vs-libro.md](informe/v2/hotel-vs-libro.md).
- **Segundo caso con solución publicada** (`casos/10-gemelos-digitales.txt`, resumido del cap. 9 del mismo libro): con registro, 4/4 diseños válidos y 0 huérfanos. Datos en `evidencia-v2/gemelos-digitales/`.
- **RQ1, corrección de los enlaces:** 19 % de precisión y 6 % de *recall* frente al libro, con equivalencia estricta. Detalle en la sección 6.
- **Réplica en CPU** (`corridas/v2-cpu/`, no versionada): registro 8/8 válidos con T=0 y 8/8 con T=0.7, también 100 % de referencias válidas.

---

## 6. Revisión humana (RQ1: ¿los enlaces son correctos?)

Las reglas comprueban la forma; si un enlace es **correcto** se mide comparándolo con una referencia humana.

### Resultado de RQ1

```powershell
python referencias/evaluar_rq1.py    # imprime las tablas y escribe informe/v2/rq1-referencias.json
```

Los diseños con registro se comparan con dos tipos de referencia:

- **Libro** (`referencias/libro/`): las soluciones publicadas en los capítulos 8 y 9 de Cervantes y Kazman, con la página de cada nodo. `extraer_libro.py` contiene la extracción y sus reglas.
- **Los dos autores** (`referencias/anotador1/` y `referencias/anotador2/`): cada uno anotó por separado los ocho casos sintéticos. Coincidieron en 109 enlaces; 53 son solo del primero y 25 solo del segundo (**κ = 0.61**, acuerdo positivo 0.74).

La equivalencia **estricta** exige el mismo significado; la **permisiva** añade coincidencias parciales de propósito. De los casos sintéticos se evalúan los siete con diseño válido a T=0.

| Referencia | Equivalencia | Precisión | Recall | F1 |
|---|---|---|---|---|
| Libro (2 casos, 7 diseños) | estricta | 19 % (30/159) | 6 % (30/526) | 0.09 |
| Libro | permisiva | 36 % (58/159) | 11 % (58/526) | 0.17 |
| Anotador 1 (7 casos) | estricta | 14 % (16/112) | 11 % (16/142) | 0.13 |
| Anotador 1 | permisiva | 24 % (27/112) | 19 % (27/142) | 0.21 |
| Anotador 2 (7 casos) | estricta | 13 % (14/112) | 12 % (14/115) | 0.12 |
| Anotador 2 | permisiva | 23 % (26/112) | 23 % (26/115) | 0.23 |

El modelo reconoce bien los drivers (56 de 58 frente al libro), pero solo 2 de sus 21 decisiones coinciden con las del libro. Ten en cuenta que:

- Los dos anotadores son los autores, por lo que el κ no refleja el acuerdo con personas ajenas al proyecto.
- No se elaboró una referencia de consenso; por eso se compara con cada anotador por separado.
- Un asistente de IA propuso la extracción del libro y las equivalencias, también las usadas para el κ; el anotador 2 las revisó y estuvo de acuerdo.
- La referencia del caso hotelero se extrajo después de conocer los diseños generados; la de gemelos digitales, antes de ejecutar el modelo.

### Repetir la revisión con otros anotadores

El procedimiento completo, que incluye una referencia de consenso, está en [protocolo/VALIDACION.md](protocolo/VALIDACION.md). En resumen:

1. `python revision.py casos mis-revisiones` crea, por caso, dos formularios independientes (`revision-A.json`, `revision-B.json`).
2. Cada revisor, **sin ver las salidas del modelo**, anota los drivers, escenarios, decisiones y elementos que espera, y sus enlaces.
3. Juntos acuerdan `consenso.json`. Luego cada uno llena `mapa_consenso` (su nodo → nodo del consenso), con lo que se calcula el **κ de Cohen** entre ambos.
4. `python alinear.py corridas/v2/registro-T0-s7/01-biblioteca mis-revisiones/01-biblioteca` prepara el mapa entre el diseño generado y el consenso. Se completa a mano.
5. `python evaluar.py corridas/v2/registro-T0-s7 informe/v2/revisado --revisiones mis-revisiones` calcula precisión, *recall* y F1.

---

## 7. Límites (léelos antes de citar los resultados)

- Las reglas garantizan que el diseño esté **bien formado**, no que sea el mejor. Un enlace puede ser válido y aun así equivocado (F9).
- Que los nombres e IDs se conserven al 100 % es en parte **por construcción**: el registro impide inventarlos. Por eso se compara con la condición sin registro.
- Los agentes responden con **decodificación restringida** (llama.cpp aplica el esquema JSON de cada contrato). Parte del cumplimiento de formato se debe a esa gramática y no al protocolo.
- Los ocho casos del lote son breves y sintéticos, solo dos casos adicionales tienen solución publicada y se usa un solo modelo pequeño (4B). Los tiempos dependen del equipo.
- Con temperatura 0, el mismo caso puede cambiar de resultado entre CPU y GPU (biblioteca fue válido en CPU y falló en GPU). Por eso todas las condiciones del lote v2 se corrieron en el mismo entorno.

---

## 8. Versiones y licencias

Qwen3.5 4B GGUF Q4_K_M (SHA-256 `a9d0a3e1…`), llama.cpp b12647 (commit `7778de0c3`, binario CPU para Windows x64 y compilación CUDA 12.4 para el lote v2, `--reasoning off`), PlantUML 1.2024.3, contexto de 5120 tokens por slot. La temperatura y la semilla quedan guardadas en cada `ejecucion.json`. Licencia MIT; el paquete conserva la licencia MIT de llama.cpp.

[llama.cpp b12647](https://github.com/ggml-org/llama.cpp/releases/tag/b12647) · [Qwen3.5](https://ollama.com/library/qwen3.5) · [PlantUML](https://plantuml.com/download)
