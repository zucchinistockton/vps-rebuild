import json,urllib.request,time
words="pay pays paypro payproadmin sdk api gw gateway cashier checkout h5 mch merchant admin open openapi portal user www m app img image docs test dev staging prod vip agent dealer settle fund finance wallet order epay easypay trade".split()
doms="<HOST> <HOST> <OWNER_NAME>.com lanjingyu.win <OWNER_NAME>.cn <OWNER_NAME>.com <OWNER_NAME>.cn <HOST>".split()
def q(n):
    try:
        r=urllib.request.urlopen("<URL>"%n,timeout=5)
        d=json.load(r)
        return ",".join(x["data"] for x in d.get("Answer",[]) if x.get("type")==1)
    except Exception as e:
        return ""
for d in doms:
    a=q(d)
    print("##",d,a,flush=True)
    for w in words:
        n=w+"."+d
        a=q(n)
        if a: print(n,a,flush=True)
        time.sleep(0.1)
