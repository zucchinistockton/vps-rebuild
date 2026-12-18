#!/bin/bash
mkdir -p /root/scan
ips="<IP> <IP> <IP> <IP> <IP> <IP> <IP> <IP> <IP> <IP> <IP> <IP> <IP> <IP> <IP> <IP> <IP> <IP> <IP> <IP> <IP> <IP> <IP> <IP> <IP> <IP> <IP> <IP> <IP> <IP> <IP> <IP> <IP> <IP> <IP> <IP> <IP> <IP> <IP> <IP> <IP> <IP> <IP> <IP> <IP> <IP> <IP> <IP>"
for ip in $ips; do
  (
   bf="/root/scan/b_$ip"
   sub=$(timeout 6 openssl s_client -connect $ip:443 -servername <HOST> </dev/null 2>/dev/null | grep -m1 'subject=')
   curl -sS -k -m 6 --resolve <HOST>:443:$ip -D "$bf.h" -o "$bf.b" "<URL>" 2>/dev/null
   code=$(head -1 "$bf.h" 2>/dev/null | tr -d '\r')
   nav=$(grep -i '^x-new-api-version' "$bf.h" 2>/dev/null | tr -d '\r')
   bsnip=$(head -c 70 "$bf.b" 2>/dev/null | tr '\n' ' ')
   cert="${sub#subject=}"
   printf '%-16s | cert=%-40s | %-22s | %s | %s\n' "$ip" "${cert:0:40}" "${code:-ERR}" "$nav" "$bsnip"
  ) &
  while [ "$(jobs -rp | wc -l)" -ge 5 ]; do wait -n 2>/dev/null; done
done
wait
