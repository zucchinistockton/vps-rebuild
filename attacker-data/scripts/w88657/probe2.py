import socket, json, ssl
def tls(h,p):
    try:
        s=socket.create_connection((h,p),timeout=5); s.settimeout(5)
        s.sendall(bytes.fromhex("16030100"))
        try: d=s.recv(200); return d[:40].hex()
        except socket.timeout: return "timeout"
    except Exception as e: return "ERR:"+str(e)
def silent(h,p):
    try:
        s=socket.create_connection((h,p),timeout=5); s.settimeout(4)
        try: d=s.recv(100); return repr(d[:40])
        except socket.timeout: return "no-bytes"
    except Exception as e: return "ERR:"+str(e)
for h,p in [("<IP>",30334),("<IP>",30334),("<IP>",30333),("<IP>",30333)]:
    print(h,p,"tls:",tls(h,p),"silent:",silent(h,p))
