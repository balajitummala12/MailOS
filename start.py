"""Run a single server process. Only open the browser after startup completes."""
import sys,threading,time,urllib.request,webbrowser
import uvicorn
def launch():
    opener=urllib.request.build_opener(urllib.request.ProxyHandler({}))
    for _ in range(60):
        try:
            with opener.open('http://127.0.0.1:8000/health',timeout=1) as response:
                if response.status==200:
                    webbrowser.open('http://127.0.0.1:8000/')
                    return
        except OSError:pass
        time.sleep(.25)
if __name__=='__main__':
    if '--open' in sys.argv:threading.Thread(target=launch,daemon=True).start()
    uvicorn.run('app:app',host='127.0.0.1',port=8000,access_log=False)
