import socket, sys
targets=[("<IP>",30333),("<IP>",30333),("<IP>",30333),("<IP>",30334),("<IP>",30333),("<IP>",30334),("<IP>",30333),("<IP>",30334),("<IP>",30333),("<IP>",30334)]
for h,p in targets:
    r={"target":f"{h}:{p}"}
    try:
        s=socket.create_connection((h,p),timeout=5)
        s.settimeout(6)
        s.sendall(b"\x13/multistream/1.0.0\n")
        try:
            d=s.recv(200)
            r["ms"]=d.hex()+" | "+repr(d[:60])
        except socket.timeout:
            r["ms"]="timeout"
        s.close()
    except Exception as e:
        r["conn"]=str(e)
    try:
        s=socket.create_connection((h,p),timeout=5); s.settimeout(6)
        s.sendall(b"GET / HTTP/1.0\r\nHost: x\r\n\r\n")
        try:
            d=s.recv(200); r["http"]=repr(d[:80])
        except socket.timeout:
            r["http"]="timeout"
        s.close()
    except Exception as e:
        r["http_conn"]=str(e)
    print(r)
