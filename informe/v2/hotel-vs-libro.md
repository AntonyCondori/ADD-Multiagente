# Caso Hotel Pricing System: diseño generado frente a la solución publicada

Fuente de la referencia: H. Cervantes y R. Kazman, *Designing Software Architectures: A Practical Approach*, 2.ª ed., Addison-Wesley, 2024, cap. 8 (iteraciones 1–3). El caso de entrada (`casos/09-hotel-pricing.txt`) es un resumen propio en español de los requisitos del libro; la solución se resume aquí sin reproducir su texto.

## Referencia (libro)

- Drivers de calidad primarios: QA-1 rendimiento (publicar en < 100 ms), QA-2 fiabilidad (100 % de cambios publicados y exportados), QA-3 disponibilidad (99,9 %), QA-4 escalabilidad (de 100 000 a 1 000 000 consultas/día), QA-5 seguridad (identidad y autorización). Los cinco están priorizados.
- Iteración 1: CQRS con microservicios de comando, consulta y exportación comunicados por eventos (Kafka); tácticas de seguridad (autenticar, autorizar, limitar acceso, cifrar); cliente web rico.
- Iteración 2: modelo de dominio en el lado de comando, base relacional en comando y documental en consulta, APIs REST.
- Iteración 3: réplicas del servicio de consulta con balanceo (rendimiento/escalabilidad), reinicio automático y redundancia pasiva (disponibilidad), Kafka como almacén de reintentos hacia el sistema de canales (fiabilidad).
- Atributos con táctica explícita en las tres iteraciones: rendimiento, disponibilidad y seguridad.

## Diseños generados con registro (temperatura 0 y 0,7; 3 iteraciones)

| Ejecución | Estado | QA del libro como driver de calidad | QA formalizados en escenario | Drivers priorizados | Atributos con táctica | Coincidencia con el libro |
| --- | --- | --- | --- | --- | --- | --- |
| T = 0, s7 | válido | 3/5 (QA-1 y QA-5 clasificados como funcionales) | 3/5 | 1 | rendimiento | 1/3 |
| T = 0,7, s7 | válido | 3/5 (QA-5 funcional, QA-2 ausente) | 3/5 | 1 | rendimiento | 1/3 |
| T = 0,7, s17 | fallido (Calidad dejó dos drivers sin escenario) | 3/5 | — | 3 | — | — |
| T = 0,7, s27 | válido | 4/5 (QA-2 ausente) | 4/5 | 1 | seguridad, rendimiento | 2/3 |

Observaciones:

1. **Estructura correcta, diseño pobre.** Los tres diseños válidos tienen 100 % de referencias válidas y menciones resueltas y ningún elemento huérfano, pero ninguno llega a la arquitectura del libro: no aparece la separación comando/consulta ni el bus de eventos, y ninguna decisión aplica una táctica de disponibilidad aunque hay un escenario de disponibilidad.
2. **Decisiones repetidas.** En dos ejecuciones las tres decisiones declaran la misma táctica («rendimiento: reducir la carga computacional»).
3. **Clasificación y priorización.** El Analista clasificó como funcionales requisitos de calidad (latencia, seguridad) y priorizó un solo driver, de modo que la cobertura de drivers priorizados (R1) se cumple con 1/1. R1 depende de la priorización del propio agente.
4. **Errores semánticos que las reglas no ven.** Un «Validador de credenciales asíncrono» implementa una decisión de rendimiento: es un enlace bien formado pero discutible, del tipo de F9.

## Condiciones de comparación en el mismo caso

- Sin registro (4 ejecuciones): 67 de 197 referencias válidas (34 %), 72 de 200 menciones resueltas (36 %), 29 de 43 elementos huérfanos (67 %). Formaliza más escenarios (6 por ejecución), incluidos atributos que el caso no pide (usabilidad, capacidad de prueba).
- Agente único (1 ejecución, 8192 tokens de contexto): no produjo un diseño válido.

## Conclusión

El caso con solución publicada confirma la ventaja estructural del registro, y muestra a la vez su límite: con un modelo de 4B, el registro garantiza que lo que se diseña esté trazado, no que se diseñe lo que un experto diseñaría. Esto refuerza la necesidad de la evaluación humana (RQ1) y de reglas sobre la priorización y la cobertura de escenarios por táctica.
