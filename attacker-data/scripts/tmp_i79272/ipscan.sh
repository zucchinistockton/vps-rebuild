#!/bin/bash
IPS="<IP> <IP> <IP> <IP> <IP> <IP> <IP> <IP> <IP> <IP> <IP> <IP> <IP> <IP> <IP> <IP> <IP>"
: > /root/tmp_i79272/ipscan.txt
for ip in $IPS; do
 for sch in http https; do
  out=$(curl -sk -m 6 -o /root/tmp_i79272/b -w "%{http_code} %{size_download}" "$sch://$ip/sdk/")
  t=$(grep -ao "<title>[^<]*" /root/tmp_i79272/b | head -1 | cut -c8-60)
  hdr=$(grep -ai "paypro" /root/tmp_i79272/b | head -1 | cut -c1-60)
  echo "$ip $sch => $out | $t | $hdr" >> /root/tmp_i79272/ipscan.txt
  sleep 1
 done
done
echo DONE >> /root/tmp_i79272/ipscan.txt
