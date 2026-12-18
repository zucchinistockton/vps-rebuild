import socket
words="pay pays paypro payproadmin sdk api gw gateway cashier checkout h5 mch merchant admin open openapi portal user www m app img image docs test dev staging prod vip agent dealer settle fund finance wallet order epay easypay trade pppay superpay pay2 pay3 payadmin adminpay payment payments cashier2".split()
doms="<HOST> <HOST> <OWNER_NAME>.com lanjingyu.win <OWNER_NAME>.cn <OWNER_NAME>.com <OWNER_NAME>.cn <HOST> <OWNER_NAME>.top".split()
def q(n):
    try:
        r=socket.getaddrinfo(n,None,socket.AF_INET)
        return sorted(set(x[4][0] for x in r))
    except Exception:
        return []
for d in doms:
    print("##",d,q(d),flush=True)
    for w in words:
        n=w+"."+d
        a=q(n)
        if a: print(n,a,flush=True)
