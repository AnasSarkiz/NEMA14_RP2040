#!/bin/bash
# usage: negotiate.sh in.json out.json "NET:w NET:w ..."
cd /home/claude/rr
export NOVIP=1 KBOX=1 RES=0.025 CLEAR=${CLEAR:-0.15}
cp $1 /tmp/ng.json
declare -A W=( [PD_VBUS]=0.3 [A_MINUS]=0.45 [A_PLUS]=0.45 [B_MINUS]=0.45 [B_PLUS]=0.45 [DATA_VBUS]=0.15 [V3V3]=0.15 [USB_DP]=0.17 [USB_DM]=0.17 )
Q=($3)
iter=0
while [ ${#Q[@]} -gt 0 ] && [ $iter -lt 45 ]; do
  iter=$((iter+1))
  n=${Q[0]}; Q=("${Q[@]:1}")
  w=${W[$n]:-0.16}
  ok=0
  for k in 1 2 3; do
    rm -f /tmp/ngo.json
    out=$(timeout 500 python3 connect.py /tmp/ng.json /tmp/ngo.json $n $w r_${n}_${iter}_$k 2>&1 | grep -E "FAIL|split nets|pieces" | tr '\n' ' ')
    [ -f /tmp/ngo.json ] && mv /tmp/ngo.json /tmp/ng.json || break
    echo "$iter $n: $out"
    echo "$out" | grep -q "'$n'" || { ok=1; break; }
  done
  if echo "$out" | grep -q "pieces \[[0-9]*\] FAIL"; then ok=1; fi
  if [ $ok = 0 ]; then
    rm -f /tmp/ngo.json
    out=$(timeout 500 python3 ripup.py /tmp/ng.json /tmp/ngo.json $n $w r_${n}_${iter}_rip 2>&1 | grep -E "FAIL|split nets|RIPPED" | tr '\n' ' ')
    echo "$iter $n RIPUP: $out"
    if [ -f /tmp/ngo.json ]; then
      mv /tmp/ngo.json /tmp/ng.json
      rn=$(echo "$out" | sed -n 's/.*RIPPED \([^ ]*\).*/\1/p' | tr ',' ' ')
      for r in $rn; do [ "$r" != "GND" ] && Q+=("$r"); done
      echo "$out" | grep -q "'$n'" && Q+=("$n")
    fi
  fi
done
cp /tmp/ng.json $2; echo "DONE queue-left: ${Q[*]}"
