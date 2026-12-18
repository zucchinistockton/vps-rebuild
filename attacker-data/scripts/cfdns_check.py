import json,urllib.request,ssl
tok=open('/root/cf_tok').read().strip(); zid=open('/root/cf_zid').read().strip(); ctx=ssl._create_unverified_context()
def api(path, method='GET', body=None):
    r=urllib.request.Request("<URL>"+path, method=method, data=json.dumps(body).encode() if body else None, headers={"Authorization":"Bearer "<REDACTED>"Content-Type":"application/json"})
    try:
        with urllib.request.urlopen(r, timeout=20, context=ctx) as x: return x.status, json.loads(x.read())
    except urllib.error.HTTPError as e: return e.code, json.loads(e.read())
s,d=api("/zones?name=<OWNER_NAME>.cn")
for z in d.get('result',[]):
    print("ZONE",z['id'],z['name'],z['status'],"paused=",z.get('paused'))
    s2,d2=api("/zones/%s/dns_records?type=A"%z['id'])
    for r in d2.get('result',[]):
        print("  A",r['name'],r['content'],"proxied=",r['proxied'],"id=",r['id'])
