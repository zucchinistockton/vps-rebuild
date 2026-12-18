#!/bin/bash
set -u
echo "== authoritative NS for <HOST> =="
timeout 10 dig +short NS <HOST> 2>/dev/null
NS=$(timeout 10 dig +short NS <HOST> 2>/dev/null | head -1)
echo "using NS=$NS"
echo "== A via authoritative =="
for h in <HOST> <HOST>; do
  echo -n "$h A: "; timeout 10 dig +short A $h @$NS 2>/dev/null | tr '\n' ' '; echo
  echo -n "$h CNAME: "; timeout 10 dig +short CNAME $h @$NS 2>/dev/null | tr '\n' ' '; echo
done
echo "== wayback CDX <HOST> =="
timeout 25 curl -s -m 20 "<URL>" 2>/dev/null | head -60
echo "== wayback CDX <HOST> =="
timeout 25 curl -s -m 20 "<URL>" 2>/dev/null | head -40
