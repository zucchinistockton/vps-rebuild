#!/bin/bash
mkdir -p /root/scan
ips="<IP> <IP> <IP> <IP>"
hosts="<HOST> <HOST> <HOST> <HOST> <HOST> <HOST> <HOST> <HOST> <HOST> <HOST> <HOST>"
for ip in $ips; do
 for h in $hosts; do
  (
   bf="/root/scan/v_${ip}_${h}"
   curl -sS -m 5 "<URL>" -H "Host: $h" -D "$bf.h" -o "$bf.b" 2>/dev/null
   code=$(head -1 "$bf.h" 2>/dev/null | tr -d '\r')
   srv=$(grep -i '^server:' "$bf.h" 2>/dev/null | tr -d '\r')
   loc=$(grep -i '^location:' "$bf.h" 2>/dev/null | tr -d '\r')
   title=$(grep -ao '<title>[^<]*</title>' "$bf.b" 2>/dev/null|head -1)
   snip=$(head -c 60 "$bf.b" 2>/dev/null | tr '\n' ' ')
   printf '%s Host=%-22s | %-24s | %-16s | %s | %s | %s\n' "$ip" "$h" "${code:-ERR}" "$srv" "$loc" "$title" "$snip"
  ) &
  while [ "$(jobs -rp | wc -l)" -ge 6 ]; do wait -n 2>/dev/null; done
 done
done
wait
