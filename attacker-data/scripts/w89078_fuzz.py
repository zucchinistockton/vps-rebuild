import socket,time,concurrent.futures,sys
HOST="<IP>"
port=int(sys.argv[1])
WL="""/healthz /health /readyz /ready /livez /live /ping /ok /status /statusz /info /version /build /about
/metrics /metrics/ /debug /debug/vars /debug/pprof/ /debug/pprof/cmdline /debug/pprof/heap /debug/pprof/goroutine /debug/pprof/symbol
/config /configs /configz /configuration /settings /env /environment /flags /args /cmdline /params
/logs /log /logfiles /logfile /files /file /read /download /export /upload /open /cat /less
/exec /shell /command /cmd /run /admin /console /dashboard /ui /manage /management
/api /api/ /api/v1 /api/v1/ /v1 /v1/ /v1beta1 /internal /internal/ /private
/api/v1/status /api/v1/info /api/v1/version /api/v1/config /api/v1/health /api/v1/metrics /api/v1/logs /api/v1/files
/v1/status /v1/info /v1/version /v1/config /v1/health /v1/metrics /v1/logs /v1/files /v1/pods /v1/nodes /v1/token
<REDACTED> /agent/v1 /agent/status /agent/config /log-agent /loglistener /listener /cls /cls/v1 /tke /tencent /proxy /forward
/watch /events /pods /pod /nodes /node /containers /container /workloads /workload /metadata /namespaces
/register /heartbeat /report /collect /collector /stream /streams /tail /tailer /attach /inspect /describe /list
/token <REDACTED> /sa /serviceaccount /serviceaccount/token <REDACTED> /vars /prometheus /stats /stat
/healthz/ /readyz/ /api/v1/readyz /api/v1/livez /healthz?verbose=1 /readyz?verbose=1
/csi /csi/ /cfs /cbs /plugin /plugin/ /csi.sock /node /node/""".split()
def fetch(path,timeout=1.2):
    try:
        s=socket.create_connection((HOST,port),timeout=timeout); s.settimeout(timeout)
        s.sendall(("GET %s HTTP/1.1\r\nHost: %s\r\nConnection: close\r\nAccept: */*\r\n\r\n"%(path,HOST)).encode())
        buf=b""; t0=time.time()
        while time.time()-t0<timeout:
            try: c=s.recv(65536)
            except Exception: break
            if not c: break
            buf+=c
            if len(buf)>60000: break
        s.close(); return buf
    except Exception: return b""
def one(path):
    b=fetch(path)
    head,_,body=b.partition(b"\r\n\r\n")
    try: code=int(head.split(b"\r\n")[0].split()[1])
    except: code=0
    return path,code,len(body),body[:120].decode("latin1").replace("\n","\\n"),b==b""
hits=[]; empty=[]
with concurrent.futures.ThreadPoolExecutor(max_workers=4) as ex:
    futs={ex.submit(one,p):p for p in WL}
    for f in concurrent.futures.as_completed(futs):
        p,code,ln,snip,e=f.result()
        if e: empty.append(p); continue
        if code==404 and snip.startswith("404 page not found"): continue
        hits.append((p,code,ln,snip))
for h in sorted(hits):
    print("%-38s code=%-4s len=%-7d %s"%h)
print("EMPTY:",len(empty),sorted(empty)[:20])
