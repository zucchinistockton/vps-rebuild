#!/bin/bash
mkdir -p /root/scan
ips="<IP> <IP>"
ports="80 443 3000 3001 4000 5000 5001 6000 7000 7001 8000 8001 8080 8081 8082 8088 8090 8443 8880 9000 9090 9500 10000 20000 2052 2053 2082 2083 2086 2087 2095 2096 30000 38080 48080"
for ip in $ips; do
 for p in $ports; do
  (
   bf="/root/scan/d_${ip}_${p}"
   curl -sS -m 3 "<URL>" -H 'Host: <HOST>' -D "$bf.h" -o "$bf.b" 2>/dev/null
   code=$(head -1 "$bf.h" 2>/dev/null | tr -d '\r')
   nav=$(grep -i '^x-new-api-version' "$bf.h" 2>/dev/null | tr -d '\r')
   srv=$(grep -i '^server:' "$bf.h" 2>/dev/null | tr -d '\r')
   title=$(grep -ao '<title>[^<]*</title>' "$bf.b" 2>/dev/null|head -1)
   match=$(grep -aoiE 'quota_per_unit|linuxdo_client_id' "$bf.b" 2>/dev/null|head -1)
   if [ -n "$code" ] || [ -n "$nav" ]; then
     printf '%s:%s | %s | %s | %s | %s | %s\n' "$ip" "$p" "${code:-ERR}" "$srv" "$nav" "$title" "$match"
   fi
  ) &
  while [ "$(jobs -rp | wc -l)" -ge 10 ]; do wait -n 2>/dev/null; done
 done
done
wait
echo DONE
