#!/bin/bash
set -u
echo "== mtr target tcp443 =="
timeout 60 mtr -n -T -P 443 -c 5 -r <IP> 2>&1 | tail -20
echo "== mtr target icmp =="
timeout 60 mtr -n -c 5 -r <IP> 2>&1 | tail -16
