#!/bin/bash
T=<IP>
declare -a H=(
"<IP> 22 rootsugar"
"<IP> 2204 Tokyo2026c4"
"<IP> 39822 y1MHMkhMtUmX8Hzme18E"
"<IP> 39822 GC2026#Vps105!pw"
"<IP> 220 pony2024"
)
for line in "${H[@]}"; do
  set -- $line
  h=$1; p=$2; pw=$3
  r=$(timeout 30 sshpass -p <REDACTED> ssh -o StrictHostKeyChecking=no -o UserKnownHostsFile=/dev/null -o ConnectTimeout=10 -p "$p" root@"$h" "timeout 7 bash -c 'cat < /dev/null > /dev/tcp/$T/22 && echo T22_OPEN || echo T22_CLOSED'" 2>/dev/null | tail -1)
  echo "$h:$p => ${r:-NO_OUTPUT}"
done
