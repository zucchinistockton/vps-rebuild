#!/bin/bash
set -u
echo "== ping target =="
ping -c 3 -W 2 <IP> 2>&1 | tail -5
echo "== traceroute target (tcp 443) =="
which traceroute mtr 2>/dev/null
timeout 40 traceroute -n -T -p 443 -m 15 -w 1 <IP> 2>&1 | tail -20
echo "== control: reach other Bifrost hosts =="
for h in <HOST> <HOST> <HOST>; do
  code=$(curl -sk -m 12 -o /dev/null -w '%{http_code}' <URL> 2>/dev/null)
  echo "$h -> http=$code"
done
echo "== common ports on target (low concurrency) =="
for p in 80 443 22 8080 8443 3000 3306 6379; do
  timeout 5 bash -c "echo > /dev/tcp/<IP>/$p" 2>/dev/null && echo "port $p OPEN" || echo "port $p closed"
done
echo "== DNS <HOST> records via public resolver on this host =="
for s in <HOST> <HOST> <HOST> <HOST> <HOST>; do
  echo -n "$s A: "; getent ahostsv4 $s | awk '{print $1}' | sort -u | tr '\n' ' '; echo
done
