#!/usr/bin/env bash
# Lote v2 por módulos: cada módulo es una condición con una temperatura y una semilla sobre los ocho casos.
# Uso: bash experimentos.sh            -> corre en orden los módulos que aún no tienen carpeta
#      bash experimentos.sh MODULO...  -> corre solo esos (p. ej. agente-unico-T0-s7 registro-T07-s27)
# Requiere el servidor activo (python servidor.py --slots N, igual a PROCESOS; en GPU: --gpu 99 --motor <llama-server CUDA>). Un módulo con carpeta ya existente se salta;
# si el servidor no responde, se detiene antes de empezar el módulo para no registrar fallos de infraestructura.
set -u
cd "$(dirname "$0")"
PY=${PYTHON:-python}
URL=${URL:-http://127.0.0.1:8080}
CASOS=${CASOS:-casos}          # carpeta o archivo .txt de entrada
SALIDA=${SALIDA:-corridas/v2}  # carpeta donde se crea cada módulo
OPC="--iteraciones 3 --correcciones 3 --procesos ${PROCESOS:-2}"
TODOS="registro-T0-s7 sin-registro-T0-s7 agente-unico-T0-s7
registro-T07-s7 registro-T07-s17 registro-T07-s27
sin-registro-T07-s7 sin-registro-T07-s17 sin-registro-T07-s27"

servidor_activo() { curl -sf "$URL/health" > /dev/null; }

for m in ${*:-$TODOS}; do
  if [ -d "$SALIDA/$m" ]; then echo "SALTADO $m (ya existe)"; continue; fi
  if ! servidor_activo; then echo "DETENIDO antes de $m: el servidor no responde en $URL"; exit 1; fi
  cond=${m%-T*}; resto=${m#$cond-T}; temp=${resto%-s*}; semilla=${resto#*-s}
  [ "$temp" = "07" ] && temp=0.7
  echo "INICIO $m $(date +%H:%M)"
  $PY -X utf8 ejecutar.py "$CASOS" "$SALIDA/$m" --condicion "$cond" --temperatura "$temp" --semilla "$semilla" $OPC
  if ! servidor_activo; then echo "AVISO $m: el servidor cayó durante el módulo; repítelo"; exit 1; fi
  echo "FIN $m $(date +%H:%M)"
done
echo "LOTE TERMINADO"
