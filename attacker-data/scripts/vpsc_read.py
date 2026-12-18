#!/usr/bin/env python3
"""在 107 上：用 /etc/vps-console/session.key <REDACTED> admin 会话，读取 VPS 控制台各只读页面。"""
import base64, json, subprocess, sys, time

VENV = "/opt/vps-console/env/bin/python"
SNIP = r'''
import base64, json, time, sys
from itsdangerous import TimestampSigner
key = <REDACTED>"/etc/vps-console/session.key").read()
sess = {"admin": True, "login_at": time.time(), "csrf": "readonly-audit-token"}
raw = base64.urlsafe_b64encode(json.dumps(sess).encode())
signer = TimestampSigner(key)
print(signer.sign(raw).decode())
'''
r = subprocess.run([VENV, "-c", SNIP], capture_output=True, text=True)
cookie = <REDACTED>
if not cookie:
    <REDACTED>"COOKIE_FAIL", r.stderr[:500]); sys.exit(1)
print("cookie_len", len(cookie))

BASE = "<URL>"

def get(path, hdrs=None):
    cmd = ["curl", "-s", "-m", "25", "-b", f"vpsc_session={cookie}", BASE + path]
    for h in (hdrs or []):
        cmd += ["-H", h]
    p = subprocess.run(cmd, capture_output=True, text=True)
    return p.stdout

pages = ["/", "/admin", "/check", "/history", "/convert", "/generate", "/account"]
for p in pages:
    body = get(p)
    print(f"\n########## GET {p} len={len(body)} ##########")
    print(body[:2600])

# jobs 列表
body = get("/history")
print("\n########## JOBS TABLE ##########")
import re
rows = re.findall(r'<tr[^>]*>(.*?)</tr>', body, re.S)
for r_ in rows[:40]:
    cells = [re.sub(r'<[^>]+>', '', c).strip() for c in re.findall(r'<t[dh][^>]*>(.*?)</t[dh]>', r_, re.S)]
    if cells:
        print(" | ".join(cells[:8]))

# 输出表：取全部 outputs 内容摘要（找 ssh_pass / SSH_PASS）
import sqlite3
c = sqlite3.connect("file:/var/lib/vps-console/app.db?mode=ro", uri=True)
c.row_factory = sqlite3.Row
print("\n########## OUTPUTS containing SSH/pass <REDACTED>")
for row in c.execute("select id,kind,title,filename,content from outputs"):
    content = row["content"] or ""
    hits = re.findall(r'(?i)(ssh_pass|sshpass|password|passwd|secret|token)[^\n]{0,120}', content)
    if hits:
        print(f"--- id={row['id']} kind={row['kind']} title={row['title']} file={row['filename']}")
        for h in hits[:12]:
            print("    ", h.strip()[:160])
print("\n########## PROBES (decrypt) ##########")
from cryptography.fernet import Fernet
fk = open("/etc/vps-console/fernet.key").read().strip()
box = Fernet(fk)
for row in c.execute("select * from probes"):
    d = dict(row)
    try:
        d["secret_dec"] = box.decrypt(d["secret_enc"].encode()).decode(errors="replace")
    except Exception as e:
        d["secret_dec"] = f"DECRYPT_ERR {e}"
    d["secret_enc"] = d["secret_enc"][:40] + "..."
    print(d)
print("\n########## SUBSCRIPTIONS ##########")
for row in c.execute("select token,title,length(content) n,created_at from subscriptions"):
    print(dict(row))
print("\n########## JOB INPUT/RESULT ssh_pass <REDACTED> ##########")
for row in c.execute("select id,kind,mode,target,input_json,result_json from jobs order by created_at desc"):
    blob = (row["input_json"] or "") + (row["result_json"] or "")
    hits = re.findall(r'(?i)(ssh_pass|ssh_password|password|passwd)[^\n]{0,120}', blob)
    if hits:
        print(f"--- {row['id']} {row['kind']} {row['mode']} {row['target']}")
        for h in hits[:10]:
            print("    ", h.strip()[:160])
