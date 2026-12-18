import urllib.request, json
env={}
for l in open("/root/.secrets/ipcook.env"):
    l=l.strip()
    if "=" in l and not l.startswith("#"):
        k,v=l.split("=",1); env[k]=v.strip()
u=env["IPCOOK_GENIPS_URL"].strip().strip("\x27").strip("\"")
print("URL_SCHEME:",u.split(":")[0],"len",len(u))
try:
    r=urllib.request.urlopen(u,timeout=30).read().decode("utf8","replace")
    print("RESP:",r[:1200])
except Exception as e:
    print("ERR",repr(e))
