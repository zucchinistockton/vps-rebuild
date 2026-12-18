import time, sys
sys.path.insert(0,"/root/w86999")
import scan_keep as K
K.load_creds()
A="<B64>"
t0=time.time(); c=K.Conn(); print("conn %.2fs"%(time.time()-t0), flush=True)
for i in range(12):
    t=time.time()
    try:
        code,h=c.req(A)
        print(i,code,"%.2fs"%(time.time()-t),flush=True)
    except Exception as e:
        print(i,"ERR",repr(e),"%.2fs"%(time.time()-t),flush=True); break
c.close()
