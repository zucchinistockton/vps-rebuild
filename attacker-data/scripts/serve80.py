import http.server,os
os.chdir('/var/www/acme')
from http.server import ThreadingHTTPServer,SimpleHTTPRequestHandler
class H(SimpleHTTPRequestHandler):
    def log_message(self,*a):
        open('/root/serve80.log','a').write('%s %s\n'%(self.command,self.path))
    def do_GET(self):
        open('/root/serve80.log','a').write('GET %s UA=%s\n'%(self.path,self.headers.get('User-Agent')))
        return super().do_GET()
ThreadingHTTPServer(('<IP>',80),H).serve_forever()
