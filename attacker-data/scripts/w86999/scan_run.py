#!/usr/bin/env python3
# Resumable rotating-exit scan (ipcook SOCKS5). Each connection = fresh exit IP (30 req/IP).
# Address index advances only after a definitive status (401 or non-401).
import sys, os, time, threading
import scan_keep as K

def main():
    addrfile, hitsfile, progfile = sys.argv[1], sys.argv[2], sys.argv[3]
    workers = int(sys.argv[4]) if len(sys.argv) > 4 else 3
    budget = int(sys.argv[5]) if len(sys.argv) > 5 else 180
    BATCH = int(sys.argv[6]) if len(sys.argv) > 6 else 30
    K.load_creds()
    addrs = [l.strip() for l in open(addrfile) if l.strip()]
    start = 0
    if os.path.exists(progfile):
        try: start = int(open(progfile).read().strip())
        except Exception: start = 0
    lock = threading.Lock()
    st = {'idx': start, 'ok': 0, 'non401': 0, 'err': 0, 'r429': 0, 'conns': 0}
    t0 = time.time()
    hits = open(hitsfile, 'a', buffering=1)
    stop = threading.Event()

    def take():
        with lock:
            if st['idx'] >= len(addrs): return None, None
            return st['idx'], addrs[st['idx']]

    def advance(i):
        with lock:
            if st['idx'] == i: st['idx'] = i + 1

    def worker():
        while not stop.is_set() and time.time() - t0 < budget:
            c = None
            attempts = 0
            i, a = take()
            if i is None: return
            try:
                c = K.Conn()
                with lock: st['conns'] += 1
                n = 0
                while n < BATCH and not stop.is_set() and time.time() - t0 < budget:
                    try:
                        code, htxt = c.req(a)
                    except Exception:
                        with lock: st['err'] += 1
                        attempts += 1
                        break
                    n += 1
                    if code == 429:
                        with lock: st['r429'] += 1
                        attempts += 1
                        break
                    advance(i)
                    if code == 401:
                        with lock: st['ok'] += 1
                    else:
                        with lock:
                            st['non401'] += 1
                            hits.write('NON401 %s %s\n' % (code, a))
                        print('HIT', code, a, flush=True)
                    i, a = take()
                    if i is None: return
                # batch exhausted -> rotate to a fresh IP for the current address
            except Exception:
                with lock: st['err'] += 1
                attempts += 1
                time.sleep(0.2)
            finally:
                try:
                    if c: c.close()
                except Exception: pass
            if attempts >= 8:
                with lock:
                    if st['idx'] == i: st['idx'] = i + 1; st['err'] += 1
                attempts = 0

    ths = [threading.Thread(target=worker, daemon=True) for _ in range(workers)]
    for t in ths: t.start()
    end = t0 + budget
    last = -1
    while time.time() < end and any(t.is_alive() for t in ths):
        time.sleep(2)
        with lock: cur = st['idx']
        if cur != last:
            open(progfile, 'w').write(str(cur)); last = cur
        if cur >= len(addrs): break
    stop.set()
    for t in ths: t.join(timeout=10)
    with lock:
        cur = st['idx']; snap = dict(st)
    open(progfile, 'w').write(str(cur))
    el = time.time() - t0
    done = snap['ok'] + snap['non401']
    print('RESULT idx=%d/%d ok401=%d non401=%d err=%d r429=%d conns=%d secs=%.0f rate=%.2f/s' % (
        cur, len(addrs), snap['ok'], snap['non401'], snap['err'], snap['r429'], snap['conns'], el,
        done / el if el else 0), flush=True)

if __name__ == '__main__':
    main()
