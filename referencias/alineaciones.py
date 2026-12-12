"""Equivalencias entre cada diseño generado y su referencia (libro para 09 y 10, anotador1 para 01 a 08).

ESTRICTA: el nodo generado significa lo mismo que el de la referencia. PERMISIVA: añade equivalencias parciales
(mismo propósito, otro alcance). En ambas, cada nodo de la referencia se usa una sola vez; lo no listado es null.
Las decisiones se emparejan por su táctica y los elementos que las implementan; el campo «alternativa» por sí solo no basta.
Propuestas por un asistente de IA a partir de los textos del registro; los autores lo verificaron con el libro y con los diseños generados..
"""
def m(texto):
    return dict(p.split("=") for p in texto.split())
H, G = "09-hotel-pricing", "10-gemelos-digitales"
ALINEACIONES = {
 (H,"registro-T0-s7"):(
  m("DRV-01=rendimiento DRV-02=fiabilidad DRV-03=disponibilidad DRV-04=escalabilidad DRV-05=seguridad DRV-07=navegador "
    "DRV-08=nube DRV-09=rest DRV-10=nativo ESC-01=fiabilidad ESC-02=disponibilidad ESC-03=escalabilidad"),
  m("DEC-01=bus ELM-03=eventos DEC-02=cqrs ELM-02=comando ELM-04=identidad")),
 (H,"registro-T07-s7"):(
  m("DRV-01=rendimiento DRV-02=disponibilidad DRV-03=escalabilidad DRV-04=seguridad DRV-05=nube DRV-06=rest DRV-07=navegador "
    "ESC-01=rendimiento ESC-02=disponibilidad ESC-03=escalabilidad"),
  m("DEC-02=bus ELM-03=eventos DEC-01=microservicios DEC-03=cqrs ELM-01=comando ELM-04=identidad")),
 (H,"registro-T07-s27"):(
  m("DRV-02=rendimiento DRV-03=escalabilidad DRV-04=disponibilidad DRV-05=seguridad DRV-06=navegador DRV-07=nube DRV-08=rest "
    "DRV-09=nativo ESC-01=rendimiento ESC-02=escalabilidad ESC-03=disponibilidad ESC-04=seguridad "
    "DEC-01=api-segura ELM-03=identidad"),
  m("DRV-01=cambiar ELM-02=pasarela")),
 (G,"registro-T0-s7"):(
  m("DRV-01=disponibilidad DRV-02=seguridad DRV-03=caudal DRV-04=latencia DRV-05=dispositivos DRV-06=aplicaciones DRV-07=nativo "
    "DRV-08=costo DRV-09=nist ESC-01=disponibilidad ESC-02=seguridad ESC-03=caudal ESC-04=latencia ELM-01=datos-planta"),
  m("DEC-01=borde ELM-05=flujo-continuo")),
 (G,"registro-T07-s7"):(
  m("DRV-01=disponibilidad DRV-02=seguridad DRV-03=caudal DRV-04=latencia DRV-05=dispositivos DRV-06=aplicaciones DRV-07=nube "
    "DRV-08=nativo DRV-09=costo DRV-10=nist ESC-01=disponibilidad ESC-02=seguridad ESC-03=caudal ESC-04=latencia"),
  m("DEC-01=colas DEC-03=continuo ELM-01=mensajes ELM-03=entrada ELM-05=flujo-continuo")),
 (G,"registro-T07-s17"):(
  m("DRV-01=disponibilidad DRV-02=seguridad DRV-03=caudal DRV-04=latencia DRV-05=dispositivos "
    "ESC-01=disponibilidad ESC-02=seguridad ESC-03=latencia ELM-01=datos-planta"),
  m("DEC-01=borde")),
 (G,"registro-T07-s27"):(
  m("DRV-01=disponibilidad DRV-02=seguridad DRV-03=caudal DRV-04=latencia DRV-05=dispositivos DRV-06=nativo DRV-07=costo "
    "DRV-08=nist ESC-01=disponibilidad ESC-02=seguridad ESC-03=caudal ESC-04=latencia DEC-01=borde ELM-01=datos-planta"),
  m("")),
 ("02-reservas","registro-T0-s7"):(
  m("DRV-01=D2 DRV-02=D4 ESC-01=E1 DEC-01=T2"), m("DEC-02=T3 ELM-01=C5 ELM-04=C4")),
 ("03-inventario","registro-T0-s7"):(
  m("DRV-01=D3 DRV-02=D4 ESC-01=E1 DEC-02=T1 ELM-01=C2 ELM-02=C3 ELM-03=C6"), m("DEC-01=T4")),
 ("04-mensajeria","registro-T0-s7"):(
  m("DRV-01=D2 ESC-01=E1 DEC-01=T2 ELM-01=C4"), m("DRV-02=D3 DEC-02=T4 ELM-04=C5")),
 ("05-museo","registro-T0-s7"):(
  m("DRV-01=D2 DRV-02=D4 ESC-01=E1 DEC-01=T1 ELM-01=C2"), m("DEC-02=T4 ELM-03=C6")),
 ("06-taller","registro-T0-s7"):(
  m("DRV-01=D3 DRV-02=D4 ESC-01=E1 DEC-01=T3 ELM-01=C5"), m("ELM-04=C3")),
 ("07-sensores","registro-T0-s7"):(
  m("DRV-01=D3 DRV-02=D4 DRV-03=D1 ESC-01=E1"), m("DEC-02=T3 ELM-01=C3")),
 ("08-archivo","registro-T0-s7"):(
  m("DRV-01=D2 DRV-02=D4 ESC-01=E1"), m("DEC-02=T2 ELM-03=C4")),
}

# Los mismos diseños frente al segundo anotador.
ANOTADOR2 = {
 ("02-reservas","registro-T0-s7"):(m("DRV-01=D2 DRV-02=D4 ESC-01=E1"), m("DEC-01=T2")),
 ("03-inventario","registro-T0-s7"):(m("DRV-01=D3 DRV-02=D4 ESC-01=E1 DEC-02=T1 ELM-01=C2"), m("ELM-03=C3")),
 ("04-mensajeria","registro-T0-s7"):(m("DRV-01=D2 ESC-01=E1 DEC-01=T2 ELM-01=C3"), m("DRV-02=D3 DEC-02=T3")),
 ("05-museo","registro-T0-s7"):(m("DRV-01=D2 DRV-02=D3 ESC-01=E1 DEC-01=T2 ELM-01=C2"), m("DEC-02=T3 ELM-03=C4")),
 ("06-taller","registro-T0-s7"):(m("DRV-01=D3 DRV-02=D4 ESC-01=E1 DEC-01=T2"), m("ELM-01=C3")),
 ("07-sensores","registro-T0-s7"):(m("DRV-01=D2 DRV-02=D3 DRV-03=D1 ESC-01=E1"), m("DEC-02=T2 ELM-01=C2")),
 ("08-archivo","registro-T0-s7"):(m("DRV-01=D2 DRV-02=D3 ESC-01=E1"), m("DEC-02=T2 ELM-03=C2")),
}

# Nodo del anotador 2 -> nodo equivalente del anotador 1 (para el κ). Los escenarios E1 y E2 coinciden en todos.
ENTRE_ANOTADORES = {
 "01-biblioteca":m("D1=D1 D2=D2 D3=D3 D4=D4 T1=T1 T2=T2 T3=T3 C1=C1 C2=C2 C3=C3 C4=C4 C5=C5"),
 "02-reservas":m("D1=D1 D2=D2 D3=D3 D4=D4 T1=T1 T2=T3 T3=T4 C1=C1 C2=C2 C3=C3 C4=C6"),
 "03-inventario":m("D1=D1 D2=D2 D3=D3 D4=D4 T1=T1 T2=T2 T3=T3 C1=C1 C2=C2 C3=C6 C4=C5"),
 "04-mensajeria":m("D1=D1 D2=D2 D3=D3 D4=D4 T1=T1 T2=T2 T3=T4 C1=C1 C2=C2 C3=C4 C4=C3"),
 "05-museo":m("D1=D1 D2=D2 D3=D4 T1=T1 T2=T2 T3=T4 C1=C1 C2=C2 C3=C4 C4=C6"),
 "06-taller":m("D1=D1 D2=D2 D3=D3 D4=D4 T1=T1 T2=T3 T3=T4 C1=C1 C2=C2 C3=C3 C4=C6"),
 "07-sensores":m("D1=D1 D2=D3 D3=D4 T1=T1 T2=T2 T3=T4 C1=C1 C2=C2 C3=C5"),
 "08-archivo":m("D1=D1 D2=D2 D3=D4 T1=T1 T2=T2 T3=T4 C1=C1 C2=C2 C3=C3 C4=C6"),
}
