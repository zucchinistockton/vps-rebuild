import socket,ssl,time,collections
HOST="<HOST>"; CTX=ssl.create_default_context()
def get(path="/health",method="GET",body=""):
    s=socket.create_connection((HOST,443),timeout=8); ss=CTX.wrap_socket(s,server_hostname=HOST); ss.settimeout(10)
    h=method+" "+path+" HTTP/1.1\r\nHost: "+HOST+"\r\nConnection: close\r\nContent-Type: application/json\r\nContent-Length: %d\r\n\r\n"%len(body)
    ss.sendall(h.encode()+body.encode()); buf=b""
    while True:
        c=ss.recv(65536)
        if not c: break
        buf+=c
    ss.close(); return buf
for i in range(20):
    r=get(); body=r.split(b"\r\n\r\n",1)[1]
    print(i, body.decode(errors="replace")[:80])
    time.sleep(0.15)
