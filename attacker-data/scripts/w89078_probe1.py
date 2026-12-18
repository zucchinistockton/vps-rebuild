import socket,sys,time
HOST="<IP>"
ports=[19095,9098,9096,9099,2020,10256,10250,30568,22]
def send(port,data,timeout=6,readint=2.0):
    try:
        s=socket.create_connection((HOST,port),timeout=timeout)
    except Exception as e:
        return "CONNECT_FAIL %s"%e
    s.settimeout(readint)
    try:
        s.sendall(data)
    except Exception as e:
        return "SEND_FAIL %s"%e
    buf=b""
    t0=time.time()
    try:
        while time.time()-t0<readint+2:
            c=s.recv(8192)
            if not c: break
            buf+=c
            if len(buf)>6000: break
    except Exception: pass
    <REDACTED>
    return repr(buf[:1500])
reqs={
 "http10": b"GET / HTTP/1.0\r\nHost: %s\r\n\r\n"%HOST.encode(),
 "http11": b"GET / HTTP/1.1\r\nHost: %s\r\nConnection: close\r\n\r\n"%HOST.encode(),
}
for p in ports:
    print("="*20,"port",p)
    for k,v in reqs.items():
        r=send(p,v)
        print(k,":",r[:600])
