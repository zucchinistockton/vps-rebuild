#!/bin/bash
mkdir -p /root/scan
ips="<IP> <IP> <IP> <IP> <IP> <IP> <IP> <IP> <IP> <IP> <IP> <IP> <IP> <IP> <IP> <IP> <IP> <IP> <IP> <IP> <IP> <IP> <IP> <IP> <IP> <IP> <IP> <IP> <IP> <IP> <IP> <IP> <IP> <IP> <IP> <IP> <IP> <IP> <IP> <IP> <IP> <IP> <IP> <IP> <IP> <IP> <IP> <IP> <IP> <IP> <IP>"
ports="80 443 3000 8080 8000 3001 8081"
for ip in $ips; do
 for p in $ports; do
  (
   bf="/root/scan/n_${ip}_${p}"
   if [ "$p" = "443" ]; then
     curl -sS -k -m 4 "<URL>" -D "$bf.h" -o "$bf.b" 2>/dev/null
   else
     curl -sS -m 4 "<URL>" -D "$bf.h" -o "$bf.b" 2>/dev/null
   fi
   code=$(head -1 "$bf.h" 2>/dev/null | tr -d '\r')
   nav=$(grep -i '^x-new-api-version' "$bf.h" 2>/dev/null | tr -d '\r')
   match=$(grep -aoiE 'quota_per_unit|linuxdo_client_id|"New API"|<title>New API' "$bf.b" 2>/dev/null | head -1)
   if [ -n "$nav" ] || [ -n "$match" ]; then
     printf 'HIT %s:%s | %s | %s | match=%s | %s\n' "$ip" "$p" "${code:-ERR}" "$nav" "$match" "$(head -c 100 $bf.b|tr '\n' ' ')"
   fi
  ) &
  while [ "$(jobs -rp | wc -l)" -ge 10 ]; do wait -n 2>/dev/null; done
 done
done
wait
echo "SCAN_DONE"
