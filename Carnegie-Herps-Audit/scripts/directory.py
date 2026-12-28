"""Exercise the site's Research navigation with its own preview, on loopback only."""
from baseline import HOME,PRIVATE
import sys,subprocess,threading,functools,shutil
site=HOME.parents[1]/'ericlaslo-website'
sys.path.insert(0,str(site))
from preview import PreviewServer,PreviewHandler
class Silent(PreviewHandler):
    def log_message(self,*args):pass
if __name__=='__main__':
    test=site/'qa/research-browser.cjs'
    local=PRIVATE/test.name
    shutil.copyfile(test,local) # Keep QA screenshots in this project.
    with PreviewServer(('127.0.0.1',0),functools.partial(Silent,directory=str(site/'dist'))) as server:
        th=threading.Thread(target=server.serve_forever,daemon=True)
        th.start()
        try:
            subprocess.run(['node',str(local),f'http://127.0.0.1:{server.server_port}/'],check=True)
        finally:
            server.shutdown()
            th.join()
