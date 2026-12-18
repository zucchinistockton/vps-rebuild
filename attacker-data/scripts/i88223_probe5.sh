#!/bin/bash
set -u
echo "===== <HOST> detail ====="
for p in / /index.html "/api/pool/poster?account=0x00" /graphql /robots.txt /manifest.json /static/js/main.7e7aaae9.chunk.js; do
  echo "--- $p ---"
  curl -sk -m 10 -D - "<URL>" 2>/dev/null | grep -iE '^HTTP/|^server:|^content-type:|^content-length:|^location:' | tr -d '\r' | head -6
  body=$(curl -sk -m 10 "<URL>" 2>/dev/null | head -c 160 | tr '\n' ' ')
  echo "BODY: $body"
done
echo "===== vhost mirror test (Host: <HOST>) ====="
for o in <IP> <IP> <IP> <IP> <IP> <IP> <IP>; do
  r=$(curl -s -m 8 -o /dev/null -w '%{http_code}|%{size_download}|%{content_type}' -H 'Host: <HOST>' "<URL>" 2>/dev/null)
  ctl=$(curl -s -m 8 -o /dev/null -w '%{http_code}|%{size_download}' -H 'Host: zzz-nonexist.example' "<URL>" 2>/dev/null)
  sr=$(curl -sk -m 8 -o /dev/null -w '%{http_code}|%{size_download}|%{content_type}' --resolve <HOST>:443:$o "<URL>" 2>/dev/null)
  echo "$o http_api=[$r] http_ctl=[$ctl] https_api=[$sr]"
done
