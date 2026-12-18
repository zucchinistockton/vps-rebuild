#!/bin/bash
PW=$(cat /root/.secrets/tencent_vps_pw | tr -d '\r\n')
O="-o StrictHostKeyChecking=no -o UserKnownHostsFile=/dev/null -o ConnectTimeout=25 -o LogLevel=ERROR -o PreferredAuthentications=<REDACTED> -o PubkeyAuthentication=no -o ServerAliveInterval=30 -o ServerAliveCountMax=20"
exec sshpass -p <REDACTED> ssh -p 22222 $O root@<IP> "bash /root/probe_persist.sh /root/s3.txt /dev/stdout 2.1"
