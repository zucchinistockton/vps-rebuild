import socket,ssl,time,json
HOST="<HOST>"; CTX=ssl.create_default_context()
A="<B64>"
def rawreq(method,path,body,extra=None,timeout=10):
    try:
        s=socket.create_connection((HOST,443),timeout=8); ss=CTX.wrap_socket(s,server_hostname=HOST); ss.settimeout(timeout)
    except Exception as e: return 0,{},b""
    b=body.encode() if isinstance(body,str) else body
    h=method+" "+path+" HTTP/1.1\r\nHost: "+HOST+"\r\nConnection: close\r\nContent-Type: application/json\r\n"
    if extra:
        for k,v in extra.items(): h+=k+": "+v+"\r\n"
    h+="Content-Length: %d\r\n\r\n"%len(b)
    try:
        ss.sendall(h.encode()+b); buf=b""
        while True:
            c=ss.recv(65536)
            if not c: break
            buf+=c
        ss.close()
    except Exception: return 0,{},b""
    head=buf.split(b"\r\n\r\n",1)[0].decode("latin1"); p=head.split("\r\n",1)[0].split(); code=int(p[1]) if len(p)>1 else 0
    hd={}
    for ln in head.split("\r\n")[1:]:
        k,_,v=ln.partition(":")
        if k.strip().lower().startswith("x-ratelimit"): hd[k.strip().lower()]=v.strip()
    return code,hd,buf.split(b"\r\n\r\n",1)[1] if b"\r\n\r\n" in buf else b""
body='{"signer":"%s"}'%A
paths=["/auth/challenge","/auth/challenge/","/AUTH/challenge","/auth//challenge","//auth/challenge","/auth/./challenge","/auth/challengE","/auth/challenge;foo","/auth/%63hallenge","/auth/challenge%2f","/auth/challenge..;/","/auth/challenge?x=1"]
for p in paths:
    c,h,b=rawreq("POST",p,body)
    print("PATH %-28s -> %s unauth_lim=%s rem=%s len=%d %s"%(p,c,h.get("x-ratelimit-limit-unauth"),h.get("x-ratelimit-remaining-unauth"),len(b),b[:60]))
    time.sleep(0.15)
for p in ["/graphql","/api/graphql"]:
    c,h,b=rawreq("GET",p,"")
    print("GET %-16s -> %s %s"%(p,c,b[:120]))
    c,h,b=rawreq("POST",p,'{"query":"{__typename}"}')
    print("POST %-15s -> %s %s"%(p,c,b[:160]))
