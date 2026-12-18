import socket,ssl,time
HOST="<HOST>"; CTX=ssl.create_default_context()
def challenge(addr):
    try:
        s=socket.create_connection((HOST,443),timeout=8); ss=CTX.wrap_socket(s,server_hostname=HOST); ss.settimeout(10)
    except Exception as e: return 0,None
    b=('{"signer":"%s"}'%addr).encode()
    h=b"POST /auth/challenge HTTP/1.1\r\nHost: "+HOST.encode()+b"\r\nConnection: close\r\nContent-Type: application/json\r\nContent-Length: "+str(len(b)).encode()+b"\r\n\r\n"
    try:
        ss.sendall(h+b); buf=b""
        while True:
            c=ss.recv(65536)
            if not c: break
            buf+=c
        ss.close()
    except Exception: return 0,None
    head=buf.split(b"\r\n\r\n",1)[0].decode("latin1"); code=int(head.split("\r\n",1)[0].split()[1]); rem=None
    for ln in head.split("\r\n")[1:]:
        k,_,v=ln.partition(":")
        if k.strip().lower()=="x-ratelimit-remaining-unauth": rem=v.strip()
    return code,rem
A="<B64>"
print("sleeping 65s for clean window", flush=True)
time.sleep(65)
seq=[]
t0=time.time()
for i in range(80):
    c,r=challenge(A); seq.append((i,c,r,round(time.time()-t0,2)))
    time.sleep(0.03)
print("elapsed",round(time.time()-t0,2))
print("first429", next((i for i,c,r,t in seq if c==429), None))
from collections import Counter
print(Counter(c for i,c,r,t in seq))
for row in seq[:70]:
    print(row)
