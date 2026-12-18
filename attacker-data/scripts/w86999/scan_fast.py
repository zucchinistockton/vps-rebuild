#!/usr/bin/env python3
# Resumable fast /auth/challenge allowlist-membership scanner.
# Each SOCKS5 connection through IPCook = a fresh residential <REDACTED> IP with its own
# ~30 req / 55s rate bucket. We batch up to BATCH requests per connection then rotate.
# 200 = allowlist member (HIT), 401 = non-member, others logged.
# Resume: persists {"consumed": N, "done": M} to PROG; on restart rescan an overlap
# window (default 500) to cover in-flight addresses lost on an unclean exit.
import sys, os, time, json, queue, threading
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import scan_keep as K

ADDR   = sys.argv[1]
OUT    = sys.argv[2]
PROG   = sys.argv[3]
WORKERS= int(sys.argv[4]) if len(sys.argv) > 4 else 4
MAXSEC = int(sys.argv[5]) if len(sys.argv) > 5 else 5400
BATCH  = int(os.environ.get('BATCH', '24'))
OVERLAP= int(os.environ.get('OVERLAP', '500'))
MAXATT = int(os.environ.get('MAXATT', '6'))

K.load_creds()
addrs = [l.strip() for l in open(ADDR) if l.strip()]
start = 0
if os.path.exists(PROG):
    try:
        d = json.load(open(PROG)); start = max(0, int(d.get('consumed', 0)) - OVERLAP)
    except Exception:
        start = 0

Q = queue.Queue()
for i in range(start, len(addrs)):
    Q.put((i, 0))
lock = threading.Lock()
st = {'done': 0, 'ok401': 0, 'hit200': 0, 'other': 0, 'err': 0, 'r429': 0,
      'conns': 0, 'skip': 0}
t0 = time.time()
stop = threading.Event()
hits = open(OUT, 'a', buffering=1)
last_flush = [0.0]

def flushprog():
    consumed = len(addrs) - Q.qsize()
    with lock:
        snap = dict(st)
    d = {'consumed': consumed, 'done': snap['done'], 'ok401': snap['ok401'],
         'hit200': snap['hit200'], 'r429': snap['r429'], 'err': snap['err'],
         'ts': time.time(), 'total': len(addrs)}
    tmp = PROG + '.tmp'
    try:
        json.dump(d, open(tmp, 'w')); os.replace(tmp, PROG)
    except Exception:
        pass

<REDACTED> worker():
    c = None
    while not stop.is_set() and time.time() - t0 < MAXSEC:
        try:
            if c is None or c.used >= BATCH:
                if c:
                    c.close(); c = None
                c = K.Conn()
                with lock:
                    st['conns'] += 1
            try:
                i, att = Q.get_nowait()
            except queue.Empty:
                break
            a = addrs[i]
            try:
                code, htxt = c.req(a)
            except Exception:
                with lock:
                    st['err'] += 1
                if att < MAXATT:
                    Q.put((i, att + 1))
                else:
                    with lock:
                        st['skip'] += 1
                    hits.write('SKIPERR %d %s\n' % (i, a))
                try:
                    c.close()
                except Exception:
                    pass
                c = None
                time.sleep(0.15)
                continue
            if code == 401:
                with lock:
                    st['ok401'] += 1; st['done'] += 1
            elif code == 200:
                with lock:
                    st['hit200'] += 1; st['done'] += 1
                hits.write('HIT200 %d %s\n' % (i, a))
                print('HIT200 %d %s' % (i, a), flush=True)
            elif code == 429:
                with lock:
                    st['r429'] += 1
                if att < MAXATT:
                    Q.put((i, att + 1))
                else:
                    with lock:
                        st['skip'] += 1
                    hits.write('SKIP429 %d %s\n' % (i, a))
                try:
                    c.close()
                except Exception:
                    pass
                c = None
                continue
            elif code in (0, -1, 502, 503, 504):
                with lock:
                    st['err'] += 1
                if att < MAXATT:
                    Q.put((i, att + 1))
                else:
                    with lock:
                        st['skip'] += 1
                    hits.write('SKIP%d %d %s\n' % (code, i, a))
                try:
                    c.close()
                except Exception:
                    pass
                c = None
                time.sleep(0.2)
            else:
                with lock:
                    st['other'] += 1; st['done'] += 1
                hits.write('NON401 %s %d %s\n' % (code, i, a))
            with lock:
                d = st['done']
            if d % 25 == 0 and time.time() - last_flush[0] > 2:
                last_flush[0] = time.time(); flushprog()
        except Exception:
            time.sleep(0.2)
    if c:
        try: c.close()
        except Exception: pass

<REDACTED> = [threading.Thread(target=worker, daemon=True) for _ in range(WORKERS)]
for t in ths: t.start()
lastrep = 0
while any(t.is_alive() for t in ths):
    time.sleep(3)
    el = time.time() - t0
    with lock:
        snap = dict(st)
    if el - lastrep >= 20:
        lastrep = el
        flushprog()
        rate = snap['done'] / el if el else 0
        left = Q.qsize()
        print('PROGRESS done=%d ok401=%d hit200=%d other=%d err=%d r429=%d skip=%d conns=%d q=%d %.1f/s eta=%.0fmin' % (
            snap['done'], snap['ok401'], snap['hit200'], snap['other'], snap['err'],
            snap['r429'], snap['skip'], snap['conns'], left, rate,
            (left / rate / 60) if rate else -1), flush=True)
stop.set()
for t in ths: t.join(timeout=5)
flushprog()
with lock:
    snap = dict(st)
print('DONE done=%d ok401=%d hit200=%d other=%d err=%d r429=%d skip=%d conns=%d secs=%.0f' % (
    snap['done'], snap['ok401'], snap['hit200'], snap['other'], snap['err'],
    snap['r429'], snap['skip'], snap['conns'], time.time() - t0), flush=True)
