#!/usr/bin/env python3
# Controlled-egress resumable /auth/challenge allowlist membership scanner.
# Runs natively on one controlled host; direct TLS to the target (no third-party proxy).
# Paces ~30 requests / 55s (the observed unauth <REDACTED> Never advances past an
# ambiguous (429/5xx/timeout) result: it retries the same address until the window frees.
# 200 -> HIT200 (allowlist member), 401 -> non-member, other -> NON401 logged.
# Resume state: JSON {"next": i, "done": n, ...} written every 10 completions.
import sys, os, time, json, socket, ssl, struct

HOST = "<HOST>"
ADDR   = sys.argv[1]
OUT    = sys.argv[2]
PROG   = sys.argv[3]
GAP    = float(sys.argv[4]) if len(sys.argv) > 4 else 2.05
MAXSEC = int(sys.argv[5]) if len(sys.argv) > 5 else 43200
MAXATT = int(os.environ.get('MAXATT', '12'))
CTX = ssl.create_default_context()

class Conn:
    def __init__(self):
        raw = socket.create_connection((HOST, 443), timeout=15)
        self.s = CTX.wrap_socket(raw, server_hostname=HOST)
        self.s.settimeout(20)
        self.buf = b''
    def close(self):
        try: self.s.close()
        except Exception: pass
    <REDACTED> req(self, signer):
        body = ('{"signer":"%s"}' % signer).encode()
        hdr = (b'POST /auth/challenge HTTP/1.1\r\nHost: ' + HOST.encode() + b'\r\n'
               b'Content-Type: application/json\r\nAccept: application/json\r\n'
               b'User-Agent: Mozilla/5.0\r\nConnection: keep-alive\r\n'
               b'Content-Length: ' + str(len(body)).encode() + b'\r\n\r\n')
        self.s.sendall(hdr + body)
        while b'\r\n\r\n' not in self.buf:
            c = self.s.recv(4096)
            if not c: raise IOError('closed-head')
            self.buf += c
        head, self.buf = self.buf.split(b'\r\n\r\n', 1)
        htxt = head.decode('latin1')
        try: code = int(htxt.split('\r\n', 1)[0].split()[1])
        except Exception: code = 0
        cl = 0; chunked = False; ra = 0
        for ln in htxt.split('\r\n')[1:]:
            k, _, v = ln.partition(':')
            k = k.strip().lower(); v = v.strip()
            if k == 'content-length':
                try: cl = int(v)
                except Exception: cl = 0
            elif k == 'transfer-encoding' and 'chunked' in v.lower(): chunked = True
            elif k == 'retry-after':
                try: ra = int(v)
                except Exception: ra = 0
        if chunked:
            while True:
                while b'\r\n' not in self.buf:
                    c = self.s.recv(4096)
                    if not c: raise IOError('closed-chunk')
                    self.buf += c
                szline, self.buf = self.buf.split(b'\r\n', 1)
                try: sz = int(szline.strip().split(b';')[0], 16)
                except Exception: sz = 0
                while len(self.buf) < sz + 2:
                    c = self.s.recv(4096)
                    if not c: raise IOError('closed-chunkbody')
                    self.buf += c
                self.buf = self.buf[sz+2:]
                if sz == 0: break
        else:
            while len(self.buf) < cl:
                c = self.s.recv(4096)
                if not c: raise IOError('closed-body')
                self.buf += c
            self.buf = self.buf[cl:]
        return code, ra

addrs = [l.strip() for l in open(ADDR) if l.strip()]
i = 0
if os.path.exists(PROG):
    try:
        d = json.load(open(PROG)); i = max(0, int(d.get('next', 0)))
    except Exception:
        i = 0
hits = open(OUT, 'a', buffering=1)
t0 = time.time()
done = 0; c401 = 0; c200 = 0; cother = 0; c429 = 0; cerr = 0; cskip = 0
conn = None
att = 0
last_send = 0.0
next_save = i + 10

def save():
    d = {'next': i, 'done': done, 'ok401': c401, 'hit200': c200, 'other': cother,
         'r429': c429, 'err': cerr, 'skip': cskip, 'ts': time.time(), 'total': len(addrs)}
    tmp = PROG + '.tmp'
    try:
        json.dump(d, open(tmp, 'w')); os.replace(tmp, PROG)
    except Exception: pass

<REDACTED> i < len(addrs) and (time.time() - t0) < MAXSEC:
    # pace
    dt = time.time() - last_send
    if dt < GAP:
        time.sleep(GAP - dt)
    last_send = time.time()
    a = addrs[i]
    try:
        if conn is None: conn = Conn()
        code, ra = conn.req(a)
    except Exception:
        cerr += 1
        try: conn.close()
        except Exception: pass
        <REDACTED> = None
        att += 1
        if att > MAXATT:
            hits.write('SKIPERR %d %s\n' % (i, a)); cskip += 1
            i += 1; att = 0
        else:
            time.sleep(0.4)
        continue
    if code == 401:
        c401 += 1; done += 1; i += 1; att = 0
    elif code == 200:
        c200 += 1; done += 1
        hits.write('HIT200 %d %s\n' % (i, a))
        print('HIT200 %d %s' % (i, a), flush=True)
        i += 1; att = 0
    elif code == 429:
        c429 += 1; att += 1
        if att > MAXATT:
            hits.write('SKIP429 %d %s\n' % (i, a)); cskip += 1
            i += 1; att = 0
        else:
            time.sleep(min(max(ra, 6), 60) if ra else 10)
    elif code in (0, -1, 500, 502, 503, 504):
        cerr += 1; att += 1
        try: conn.close()
        except Exception: pass
        <REDACTED> = None
        if att > MAXATT:
            hits.write('SKIP%d %d %s\n' % (code, i, a)); cskip += 1
            i += 1; att = 0
        else:
            time.sleep(4)
    else:
        cother += 1; done += 1
        hits.write('NON401 %s %d %s\n' % (code, i, a))
        i += 1; att = 0
    if i >= next_save:
        save(); next_save = i + 10
        el = time.time() - t0
        print('IDX %d (401=%d 200=%d other=%d 429=%d err=%d skip=%d %.1f/min)' % (
            i, c401, c200, cother, c429, cerr, cskip, done / el * 60 if el else 0), flush=True)
save()
print('EXIT next=%d/%d done=%d 401=%d 200=%d other=%d 429=%d err=%d skip=%d' % (
    i, len(addrs), done, c401, c200, cother, c429, cerr, cskip), flush=True)
