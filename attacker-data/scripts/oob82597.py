import os,ssl,json,time,urllib.parse,urllib.request
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
LOG='/root/oob82597.log'
def log(s):
    try:
        with open(LOG,'a') as f: f.write(str(s)+'\n')
    except Exception: pass
<REDACTED> fetch(url,method='GET',data=None,headers=None,to=25):
    ctx=ssl.create_default_context(); ctx.check_hostname=False; ctx.verify_mode=ssl.CERT_NONE
    op=urllib.request.build_opener(urllib.request.ProxyHandler({}),urllib.request.HTTPSHandler(context=ctx))
    h={'User-Agent':'Mozilla/5.0','Accept':'*/*'}
    if headers: h.update(headers)
    if data is not None and 'Content-Type' not in h: h['Content-Type']='application/x-www-form-urlencoded'
    req=urllib.request.Request(url,data=data,method=method,headers=h)
    try:
        with op.open(req,timeout=to) as x:
            return x.status, x.read()[:200000], x.headers.get('Content-Type','text/plain')
    except urllib.error.HTTPError as e:
        try: body=e.read()[:200000]
        except Exception: body=b''
        return e.code, body, (e.headers.get('Content-Type') if e.headers else 'text/plain') or 'text/plain'
class H(BaseHTTPRequestHandler):
    protocol_version='HTTP/1.1'; timeout=30
    def log_message(self,*a): pass
    <REDACTED> _body(self):
        n=int(self.headers.get('Content-Length') or 0)
        return self.rfile.read(n) if n>0 else b''
    def _send(self,code,body=b'',ctype='text/plain',extra=None):
        if isinstance(body,str): body=body.encode()
        self.send_response(code); self.send_header('Content-Type',ctypes or 'text/plain') if False else self.send_header('Content-Type',ctype)
        self.send_header('Content-Length',str(len(body)))
        for k,v in (extra or {}).items(): self.send_header(k,v)
        self.end_headers()
        if body: self.wfile.write(body)
    def do_GET(self): self.handle_any()
    def do_POST(self): self.handle_any()
    def do_PUT(self): self.handle_any()
    def handle_any(self):
        try: b=self._body()
        except Exception: b=b''
        src=self.client_address[0]
        u=urllib.parse.urlparse(self.path); q=urllib.parse.parse_qs(u.query)
        code=(q.get('code') or [''])[0]
        tgt=(q.get('u') or [''])[0]
        log('=== %s %s from %s code=%s u=%s B=%d'%(self.command,self.path[:300],src,code,tgt,len(b)))
        # path form /f/<percent-encoded-url>  (for callbacks that only GET a fixed path)
        if not tgt and u.path.startswith('/f/'):
            tgt=urllib.parse.unquote(u.path[3:])
        if not tgt:
            return self._send(200,'{"ok":1,"oob":"oob82597"}','application/json')
        # decide relayed method: everything except the initial browser GET -> forward original method+body
        m=self.command; body=b if m in ('POST','PUT','PATCH') else None
        fh={}
        for k in ('Content-Type','Authorization','X-Device-Id','Accept'):
            if self.headers.get(k): fh[k]=self.headers.get(k)
        try:
            st,rbody,rct=fetch(tgt,m,body if m!='GET' else None,fh)
            log('  >> FETCH %s %s -> %s len=%d'%(m,tgt,st,len(rbody)))
            return self._send(st,rbody,rct or 'text/plain')
        except Exception as e:
            log('  >> FETCH-ERR %s %r'%(tgt,e))
            return self._send(502,('fetch-error: %r'%e))
class S(ThreadingHTTPServer):
    daemon_threads=True; allow_reuse_address=True; request_queue_size=256
    def get_request(self):
        sock,addr=super().get_request(); sock.settimeout(20)
        try: ssock=CTX.wrap_socket(sock,server_side=<REDACTED>
        except Exception:
            try: sock.close()
            except Exception: pass
            <REDACTED>
        ssock.settimeout(30); return ssock,addr
CTX=None
if __name__=='__main__':
    CTX=ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER)
    CTX.load_cert_chain('/root/.acme.sh/oob82597.<OWNER_NAME>.com_ecc/fullchain.cer','/root/.acme.sh/oob82597.<OWNER_NAME>.com_ecc/oob82597.<OWNER_NAME>.com.key')
    srv=S(('<IP>',8450),H); log('LISTEN8450 t=%s'%time.strftime('%H:%M:%S')); srv.serve_forever()
