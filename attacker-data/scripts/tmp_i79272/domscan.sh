#!/bin/bash
HOSTS="666clouds.<OWNER_NAME>.com akile.<OWNER_NAME>.com api.<OWNER_NAME>.com bandwagonhost.<OWNER_NAME>.com bwh194.<OWNER_NAME>.com bytevirt.<OWNER_NAME>.com cdk-mvp.<OWNER_NAME>.com cdn1.<OWNER_NAME>.com cpalos.<OWNER_NAME>.com delux.<OWNER_NAME>.com demo.<OWNER_NAME>.com dmit62.<OWNER_NAME>.com dmitipv6.<OWNER_NAME>.com dmit.<OWNER_NAME>.com flux.<OWNER_NAME>.com gc105c2.<OWNER_NAME>.com gc105.<OWNER_NAME>.com greencloudc2.<OWNER_NAME>.com greencloudvps.<OWNER_NAME>.com greenvpsc2.<OWNER_NAME>.com greenvps.<OWNER_NAME>.com iij58.<OWNER_NAME>.com iij.<OWNER_NAME>.com iijweb.<OWNER_NAME>.com <OWNER_NAME>.com mall-mvp.<OWNER_NAME>.com opsdev.<OWNER_NAME>.com pay-mvp.<OWNER_NAME>.com racknerd.<OWNER_NAME>.com redeem-demo.<OWNER_NAME>.com redeem.<OWNER_NAME>.com rn150.<OWNER_NAME>.com rnseattle.<OWNER_NAME>.com shop.<OWNER_NAME>.com softbank.<OWNER_NAME>.com softbankweb.<OWNER_NAME>.com sub.<OWNER_NAME>.com tools.<OWNER_NAME>.com vps.<OWNER_NAME>.com www.<OWNER_NAME>.com <HOST> <HOST> <HOST> <HOST> <HOST> <HOST> <HOST> www.lanjingyu.win lanjingyu.win <OWNER_NAME>.cn www.<OWNER_NAME>.cn shop.<OWNER_NAME>.com www.<OWNER_NAME>.com"
: > /root/tmp_i79272/domscan.txt
for h in $HOSTS; do
 for p in /sdk/ /adminApi/auth/login; do
  out=$(curl -sk -m 7 -o /root/tmp_i79272/db -w "%{http_code} %{size_download}" "<URL>")
  t=$(grep -ao "<title>[^<]*" /root/tmp_i79272/db | head -1 | cut -c8-40)
  m=$(grep -aoiE "PaySDK|PayPro|PIXEL|超级支付|PayPro Admin Restricted" /root/tmp_i79272/db | head -1)
  echo "$h$p => $out | $t | $m" >> /root/tmp_i79272/domscan.txt
  sleep 0.5
 done
done
echo DONE >> /root/tmp_i79272/domscan.txt
