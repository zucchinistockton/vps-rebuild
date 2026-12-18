#!/bin/bash
hosts="<IP> <IP> <IP> <IP> <IP> <IP>"
vh="<HOST> <HOST> <HOST> <HOST> <HOST> <HOST> <HOST> <HOST>"
for h in $hosts; do
  echo "##### $h"
  for scheme in http https; do
    for v in DEFAULT $vh; do
      if [ "$v" = "DEFAULT" ]; then hh="$h"; else hh="$v"; fi
      out=$(curl -sk -m 6 -o /dev/null -D - -H "Host: $hh" ${scheme}://$h/ 2>/dev/null | tr -d '\r' | awk 'NR==1{print $2} /^Server:/{printf "%s", $2} /^Content-Length:/{printf " len=%s",$2} /^Location:/{printf " loc=%s",$2}')
      [ -n "$out" ] && echo "  $scheme $hh -> $out"
    done
  done
done
