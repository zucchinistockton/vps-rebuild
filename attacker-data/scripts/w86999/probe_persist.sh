#!/bin/bash
# Persistent resumable /auth/challenge membership probe.
# usage: probe_persist.sh <listfile> <outfile|/dev/stdout> [gap] [start_index]
# appends: "NON401 <code> <idx> <addr> <body>" for any non-401, "IDX <n>" every 10, "SKIP*" on giveup.
set -u
LIST=$1; OUT=$2; GAP=${3:-2.1}
U=<URL>
START=${4:-0}
if [ "$START" = "0" ] && [ -f "$OUT" ]; then
  START=$(grep '^IDX ' "$OUT" 2>/dev/null | tail -1 | awk '{print $2}')
  START=${START:-0}
fi
i=0
while IFS= read -r a; do
  i=$((i+1))
  [ "$i" -le "$START" ] && continue
  [ -z "$a" ] && continue
  att=0
  while :; do
    att=$((att+1))
    body=$(curl -s -m 25 -w '\n%{http_code}' -X POST -H 'Content-Type: application/json' --data "{\"signer\":\"$a\"}" "$U" 2>/dev/null)
    code=$(printf '%s' "$body" | tail -n1)
    rb=$(printf '%s' "$body" | head -n-1 | head -c 200 | tr '\n' ' ')
    if [ "$code" = "401" ]; then break; fi
    if [ "$code" = "429" ]; then
      if [ "$att" -ge 10 ]; then echo "SKIP429 $i $a" >> "$OUT"; break; fi
      sleep 10; continue
    fi
    if [ "$code" = "000" ] || [ -z "$code" ]; then
      if [ "$att" -ge 6 ]; then echo "SKIPERR $i $a" >> "$OUT"; break; fi
      sleep 3; continue
    fi
    echo "NON401 $code $i $a $rb" >> "$OUT"
    break
  done
  if [ $((i % 10)) -eq 0 ]; then echo "IDX $i" >> "$OUT"; fi
  sleep "$GAP"
done < "$LIST"
echo "DONE $i" >> "$OUT"
