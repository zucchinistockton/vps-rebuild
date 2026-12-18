#!/bin/bash
# runs ON an exit host. stdin: one SS58 address per line.
set -u
U=<URL>
GAP=${GAP:-2.5}
i=0; ok=0; non=0
while IFS= read -r a; do
  [ -z "$a" ] && continue
  i=$((i+1))
  att=0
  while :; do
    att=$((att+1))
    body=$(curl -s -m 25 -w '\n%{http_code}' -X POST -H 'Content-Type: application/json' --data "{\"signer\":\"$a\"}" "$U" 2>/dev/null)
    code=$(printf '%s' "$body" | tail -n1)
    rb=$(printf '%s' "$body" | head -n-1 | head -c 220 | tr '\n' ' ')
    case "$code" in
      401) ok=$((ok+1)); break;;
      429) if [ $att -ge 8 ]; then echo "GIVEUP429 $a"; break; fi; sleep 11; continue;;
      000|"") if [ $att -ge 6 ]; then echo "ERR $a"; break; fi; sleep 3; continue;;
      *) non=$((non+1)); echo "NON401 $code $a $rb"; break;;
    esac
  done
  if [ $((i % 15)) -eq 0 ]; then echo "PROGRESS $i ok=$ok non=$non"; fi
  sleep "$GAP"
done
echo "DONE total=$i ok401=$ok non401=$non"
