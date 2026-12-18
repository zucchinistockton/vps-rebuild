import socket,ssl,time,json,sys
HOST="<IP>"
PORTS=[19095,9098,9096,9099,2020,10250,10256,30568]
PATHS=["/","/healthz","/metrics","/debug/pprof/","/debug/vars","/version","/api/v1","/token","/varz","/config","/api","/readyz"]
def raw_connect(port,timeout=4):
    try:
        s=socket.create_connection((HOST,port),timeout=timeout); s.settimeout(1.5)
        try: d=s.recv(256)
        except Exception: d=b""
        s.close(); return d
    except Exception as e: return ("ERR %s"%e).encode()
def http(port,path,timeout=4,method="GET"):
    for _ in range(2):
        try:
            s=socket.create_connection((HOST,port),timeout=timeout); s.settimeout(timeout)
            s.sendall(("%s %s HTTP/1.1\r\nHost: %s\r\nConnection: close\r\nAccept: */*\r\n\r\n"%(method,path,HOST)).encode())
            buf=b""; t0=time.time()
            while time.time()-t0<timeout:
                try: c=s.recv(65536)
                except Exception: break
                if not c: break
                buf+=c
                if len(buf)>50000: break
            s.close()
            if buf: return buf
        except Exception: pass
        <REDACTED>
    return b""
def parse(b):
    head,_,body=b.partition(b"\r\n\r\n")
    lines=head.decode("latin1").split("\r\n")
    try: code=int(lines[0].split()[1])
    except: code=0
    hdrs={}
    for l in lines[1:]:
        k,_,v=l.partition(":"); hdrs.setdefault(k.strip().lower(),v.strip())
    return code,hdrs,body
print("HOST",HOST)
for port in PORTS:
    print("="*20,"PORT",port,"banner_len",len(raw_connect(port)),repr(raw_connect(port)[:120]))
    for p in PATHS:
        b=http(port,p)
        code,h,body=parse(b)
        if code==404 and body.strip()==b"404 page not found": continue
        if b==b"": 
            print("  %-18s NO_RESPONSE"%p); continue
        print("  %-18s code=%s len=%d ct=%s srv=%s body=%s"%(p,code,len(body),h.get("content-type",""),h.get("server",""),body[:110].decode("latin1").replace("\n","\\n")))
# h2 prior knowledge
print("="*20,"h2 preface")
for port in PORTS:
    try:
        s=socket.create_connection((HOST,port),timeout=4); s.settimeout(3)
        s.sendall(b"PRI * HTTP/2.0\r\n\r\nSM\r\n\r\n\x00\x00\x00\x04\x00\x00\x00\x00\x00")
        d=s.recv(200); s.close()
        print(port,repr(d[:100]))
    except Exception as e: print(port,"ERR",e)
# TLS certs
print("="*20,"TLS")
for port in (10250,30568,19095,9098,9096,9099,2020,10256):
    try:
        ctx=ssl._create_unverified_context()
        s=socket.create_connection((HOST,port),timeout=5)
        ss=ctx.wrap_socket(s,server_hostname=HOST)
        cert=ss.getpeercert(binary_form=False)
        print(port,"TLS_OK",cert.get("subject"),cert.get("subjectAltName"))
        ss.close()
    except Exception as e:
        print(port,"no_tls",str(e)[:80])
