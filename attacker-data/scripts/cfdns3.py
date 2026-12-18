import json,urllib.request,ssl,sys
tok=open('/root/.secrets/cf_token').read().strip()
ctx=ssl._create_unverified_context()
def api(path,method='GET',body=None):
    r=urllib.request.Request("<URL>"+path,method=method,data=json.dumps(body).encode() if body else None,headers={"Authorization":"Bearer "<REDACTED>"Content-Type":"application/json"})
    try:
        with urllib.request.urlopen(r,timeout=25,context=ctx) as x: return x.status,json.loads(x.read())
    except urllib.error.HTTPError as e: return e.code,json.loads(e.read())
zid='<HEX>'
s,d=api("/zones/%s/dns_records?type=A&per_page=100&name=oob82597.<OWNER_NAME>.com"%zid)
print("existing",s,[(r['id'],r['content'],r['proxied']) for r in d.get('result',[])])
# ensure proxied=False
for r in d.get('result',[]):
    if r['proxied']:
        s2,d2=api("/zones/%s/dns_records/%s"%(zid,r['id']),'PATCH',{"proxied":False})
        print("unproxy",s2,(d2.get('result') or {}).get('proxied'))
