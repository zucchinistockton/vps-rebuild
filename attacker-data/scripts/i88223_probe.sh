#!/bin/bash
set -u
echo "== whoami/egress =="
hostname; curl -4 -s -m 10 <URL> 2>/dev/null; echo
echo "== DNS =="
getent ahostsv4 <HOST> | awk '{print "<HOST>",$1}' | sort -u
getent ahostsv4 <HOST> | awk '{print "<HOST>",$1}' | sort -u
echo "== TCP connect <IP> =="
for p in 80 443 22; do
  timeout 6 bash -c "echo > /dev/tcp/<IP>/$p" 2>/dev/null && echo "port $p OPEN" || echo "port $p CLOSED/timeout"
done
echo "== curl http 80 =="
curl -s -m 12 -D - -o /dev/null -H 'Host: <HOST>' <URL> 2>&1 | head -20
echo "== curl https 443 SNI <HOST> =="
curl -sk -m 12 -D - -o /dev/null --resolve <HOST>:443:<IP> <URL> 2>&1 | head -20
echo "== curl https 443 SNI <HOST> =="
curl -sk -m 12 -D - -o /dev/null --resolve <HOST>:443:<IP> <URL> 2>&1 | head -20
echo "== known endpoint =="
curl -sk -m 15 -D - --resolve <HOST>:443:<IP> '<URL>' 2>&1 | head -30
