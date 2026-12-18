#!/bin/bash
set -u
hosts="<HOST> <HOST> <HOST> <HOST> <HOST> <HOST> <HOST> <HOST> <HOST> <HOST> <HOST> <HOST> <HOST>"
echo "== DNS =="
for h in $hosts <HOST> <HOST>; do
  ips=$(getent ahostsv4 $h 2>/dev/null | awk '{print $1}' | sort -u | tr '\n' ',')
  echo "$h -> ${ips:-NXDOMAIN}"
done
echo "== HTTP root + poster probe =="
for h in $hosts <HOST>; do
  r=$(curl -sk -m 10 -o /dev/null -w '%{http_code}|%{size_download}|%{remote_ip}|%{content_type}' "<URL>" 2>/dev/null); rc=$?
  p=$(curl -sk -m 10 -o /dev/null -w '%{http_code}|%{size_download}' "<URL>" 2>/dev/null)
  echo "$h root:[$r rc=$rc] poster:[$p]"
done
