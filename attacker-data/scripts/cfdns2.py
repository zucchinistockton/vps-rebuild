import json,urllib.request,ssl,sys
tok=open('/root/.secrets/cf_token').read().strip(); ctx=ssl._create_unverified_context()
def api(path, method='GET', body=None):
    r=urllib.request.Request("<URL>"+path, method=method, data=json.dumps(body).encode() if body else None, headers={"Authorization":"Bearer "<REDACTED>"Content-Type":"application/json"})
    try:
        with urllib.request.urlopen(r, timeout=25, context=ctx) as x: return x.status, json.loads(x.read())
    except urllib.error.HTTPError as e: return e.code, json.loads(e.read())
except_=0
s,d=api("/zones?per_page=50")
print("zones",s, d.get('result_info',{}).get('total_count'))
for z in d.get('result',[]): print("  ZONE",z['name'],z['status'])
act=sys.argv[1] if len(sys.argv)>1 else 'probe'
for zn in ["<OWNER_NAME>.cn","<OWNER_NAME>.com","<HOST>","<HOST>"]:
    s,d=api("/zones?per_page=50&name="+zn)
    res=d.get('result',[])
    print("filter",zn,s,len(res))
    for z in res:
        s2,d2=api("/zones/%s/dns_records?type=A&per_page=100&name=oob82597.%s"%(z['id'],zn))
        print("   oob82597 in",zn,s2,[(r['id'],r['content'],r.get('proxied')) for r in d2.get('result',[])])
        if act=='create' and s2==200 and not d2.get('result'):
            s3,d3=api("/zones/%s/dns_records"%z['id'],'POST',{"type":"A","name":"oob82597","content":"<IP>","ttl":60,"proxied":False})
            print("   CREATE",zn,s3,(d3.get('result') or {}).get('id'),d3.get('errors'))
