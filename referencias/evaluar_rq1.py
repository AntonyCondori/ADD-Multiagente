"""Precisión, recall y F1 de los enlaces generados frente a cada referencia (RQ1). Uso: python referencias/evaluar_rq1.py"""
import json, sys
from pathlib import Path
AQUI = Path(__file__).resolve().parent; RAIZ = AQUI.parent
sys.path[:0] = [str(RAIZ), str(AQUI)]
from alineaciones import ALINEACIONES, ANOTADOR2, ENTRE_ANOTADORES
from marco.diseno import enlaces
from marco.modelo import leer, guardar
from revision import referencia, TIPOS_ENLACE
CARPETA = {"09-hotel-pricing":"hotel-pricing","10-gemelos-digitales":"gemelos-digitales"}
GRUPOS = {"DRV":"drivers","ESC":"escenarios","DEC":"decisiones","ELM":"elementos"}

def medir(r, ref, mapa):
    esperados = referencia(ref); gen = enlaces(r)
    ids = {x["id"] for g in GRUPOS.values() for x in r[g]}
    mapa = {k:k.split("-")[0]+"-"+v for k,v in mapa.items()}
    if set(mapa)-ids or set(mapa.values())-set(ref["nodos"]) or len(set(mapa.values())) != len(mapa):
        raise ValueError(f"Alineación inválida: {set(mapa)-ids} {set(mapa.values())-set(ref['nodos'])}")
    ok = {(mapa.get(a),t,mapa.get(b)) for a,t,b in gen} & esperados
    tipos = {t:[sum(x[1]==t for x in s) for s in (ok,gen,esperados)] for t in TIPOS_ENLACE}
    nodos = {p:[sum(k.startswith(p) for k in mapa), len(r[g]), sum(k.startswith(p) for k in ref["nodos"])] for p,g in GRUPOS.items()}
    return {"enlaces":[len(ok),len(gen),len(esperados)],"por_tipo":tipos,"nodos":nodos,"coincidencias":sorted(map(list,ok))}

def kappa():
    """κ de Cohen sobre todos los pares tipados posibles entre los nodos del anotador 1."""
    s = [0,0,0,0]
    for caso, mapa in ENTRE_ANOTADORES.items():
        d1, d2 = leer(AQUI/"anotador1"/f"{caso}.json"), leer(AQUI/"anotador2"/f"{caso}.json")
        mapa = {**mapa,"E1":"E1","E2":"E2"}; n = lambda x: x[:4]+mapa[x[4:]]
        a, b = referencia(d1), {(n(x),t,n(y)) for x,t,y in referencia(d2)}
        cuenta = lambda p: sum(k.startswith(p) for k in d1["nodos"])
        pares = sum(cuenta(x)*cuenta(y) for x,y in TIPOS_ENLACE.values())
        s = [i+j for i,j in zip(s,(len(a&b),len(a-b),len(b-a),pares-len(a|b)))]
    ambos, uno, dos, ninguno = s; n = sum(s); po = (ambos+ninguno)/n
    pe = ((ambos+uno)*(ambos+dos)+(ninguno+uno)*(ninguno+dos))/n**2
    return {"ambos":ambos,"solo_1":uno,"solo_2":dos,"ninguno":ninguno,"kappa":(po-pe)/(1-pe),"acuerdo_positivo":2*ambos/(2*ambos+uno+dos)}

def prf(c, g, e): return c/g if g else 0, c/e if e else 0, 2*c/(g+e) if g+e else 0

if __name__ == "__main__":
    salida, total = [], {}
    filas = [("libro" if c in CARPETA else "anotador1",c,k,v) for (c,k),v in ALINEACIONES.items()]
    filas += [("anotador2",c,k,v) for (c,k),v in ANOTADOR2.items()]
    for fuente,caso,corrida,(estricta,parcial) in filas:
        ruta = RAIZ/"evidencia-v2"/CARPETA.get(caso,"")/corrida/caso
        info, r, ref = leer(ruta/"ejecucion.json"), leer(ruta/"registro.json"), leer(AQUI/fuente/f"{caso}.json")
        if info["estado"] != "valido" or info["sha256_requisitos"] != ref["sha256_requisitos"]:
            raise ValueError(f"{caso} {corrida}: no es válido o usa otros requisitos.")
        for nivel, mapa in (("estricta",estricta),("permisiva",{**estricta,**parcial})):
            x = medir(r,ref,mapa); salida.append({"referencia":fuente,"caso":caso,"corrida":corrida,"nivel":nivel,**x})
            for clave in ((fuente,nivel),)+(((fuente,nivel,caso),) if fuente == "libro" else ()):
                t = total.setdefault(clave,{"todos":[0,0,0],**{k:[0,0,0] for k in TIPOS_ENLACE},**{k:[0,0,0] for k in GRUPOS}})
                for k,v in (("todos",x["enlaces"]),*x["por_tipo"].items(),*x["nodos"].items()):
                    t[k] = [a+b for a,b in zip(t[k],v)]
            print(f"{caso:22}{corrida:18}{nivel:10}",x["enlaces"],"P=%.2f R=%.2f F1=%.2f"%prf(*x["enlaces"]),x["nodos"])
    for k,t in total.items():
        print("\n",*k)
        for n,v in t.items(): print(f"   {n:16}{v}  P=%.2f R=%.2f F1=%.2f"%prf(*v))
    k = kappa(); print("\nentre anotadores",k)
    guardar(RAIZ/"informe"/"v2"/"rq1-referencias.json",{"entre_anotadores":k,"ejecuciones":salida,"totales":{" / ".join(k):v for k,v in total.items()}})
