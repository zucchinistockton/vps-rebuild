import json,urllib.request,ssl,sys
tok=open('/root/.secrets/cf_token').read().strip(); ctx=ssl._create_unverified_context()
def api(path, method='GET', body=None):
    r=urllib.request.Request("<URL>"+path, method=method, data=json.dumps(body).encode() if body else None, headers={"Authorization":"Bearer "<REDACTED>"Content-Type":"application/json"})
    try:
        with urllib.request.urlopen(r, timeout=20, context=ctx) as x: return x.status, json.loads(x.read())
    except urllib.error.HTTPError as e: return e.code, json.loads(e.read())
s,d=api("/zones?name=<OWNER_NAME>.cn")
print("zones",s,[ (z['id'],z['status'],z.get('paused')) for z in d.get('result',[])])
act=sys.argv[1] if len(sys.argv)>1 else 'list'
if act=='create':
    zid=[z['id'] for z in d.get('result',[])][0]
    s,d=api("/zones/%s/dns_records"%zid,'POST',{"type":"A","name":"oob82597","content":"<IP>","ttl":60,"proxied":False})
    print("create",s,(d.get('result') or {}).get('id'), (d.get('errors') if s>=400 else 'ok'))
elif act=='del':
    zid=[z['id'] for z in d.get('result',[])][0]
    s,d=api("/zones/%s/dns_records?name=oob82597.<OWNER_NAME>.cn"%zid)
    for r in d.get('result',[]):
        print("del",r['id'],api("/zones/%s/dns_records/%s"%(zid,r['id']),'DELETE')[0])
elif act=='list':
    zid=[z['id'] for z in d.get('result',[])][0]
    s,d=api("/zones/%s/dns_records?per_page=100"%zid)
    for r in d.get('result',[]):
        print(r['type'],r['name'],r.get('content'),r.get('proxied'),r['id'])
