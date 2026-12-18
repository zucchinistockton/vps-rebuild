import socket,time
HOST="<IP>"
PORTS=[19095,9098,9096,9099,10256,2020]
PATHS=["/","/metrics","/health","/healthz","/readyz","/livez","/ready","/liveness","/status","/info","/version","/config","/configz","/debug/pprof/","/debug/pprof/goroutine?debug=1","/debug/vars","/env","/stats","/stats/prometheus","/api","/api/v1","/api/v1/status","/api/v1/config","/api/v1/metrics","/api/v1/health","/api/v1/pods","/logs","/log","/token","/token/kubelet","/serviceaccount/token","/var/run/secrets/<HOST>/serviceaccount/token","/api/v1/nodes","/containers","/v1","/v1/status","/system/status","/ping","/ok","/.well-known/openid-configuration"]
def get(port,path,timeout=5):
    try:
        s=socket.create_connection((HOST,port),timeout=timeout); s.settimeout(timeout)
        req="GET %s HTTP/1.1\r\nHost: %s:%d\r\nConnection: close\r\nUser-Agent: curl/8.0\r\nAccept: */*\r\n\r\n"%(path,HOST,port)
        s.sendall(req.encode())
        buf=b""; t0=time.time()
        while time.time()-t0<6:
            try: c=s.recv(8192)
            except Exception: break
            if not c: break
            buf+=c
            if len(buf)>20000: break
        s.close()
        return buf
    except Exception as e:
        return b"ERR "+str(e).encode()
def parse(b):
    if b.startswith(b"ERR"): return (0,{},b.decode()[:120])
    head,_,body=b.partition(b"\r\n\r\n")
    lines=head.decode("latin1").split("\r\n")
    try: code=int(lines[0].split()[1])
    except: code=0
    hdrs={}
    for ln in lines[1:]:
        k,_,v=ln.partition(":"); hdrs[k.strip().lower()]=v.strip()
    return (code,hdrs,body)
for p in PORTS:
    print("#"*10,"PORT",p)
    for path in PATHS:
        b=get(p,path)
        code,h,body=parse(b)
        if code==404 and body.strip()==b"404 page not found": 
            continue
        snippet=body[:300].decode("latin1").replace("\n","\\n")
        print("%-55s %s len=%d ct=%s body=%s"%(path,code,len(body),h.get("content-type",""),snippet))
