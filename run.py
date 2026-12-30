"""Launch a browser when local server is ready."""
import os, threading, time, urllib.request, webbrowser
os.environ.setdefault('HF_HUB_DISABLE_XET','1')
os.environ.setdefault('OMP_NUM_THREADS','2')
os.environ.setdefault('MKL_NUM_THREADS','2')
import uvicorn
PORT=int(os.environ.get('SUA_PORT','8000'))
url=f'http://127.0.0.1:{PORT}'
def open_when_ready():
    for _ in range(120):
        try:
            with urllib.request.urlopen(url+'/api/state',timeout=2) as response:
                if response.status==200:
                    webbrowser.open(url);return
        except Exception:time.sleep(1)
if __name__=='__main__':
    print(f'Smart University Assistant: {url}')
    threading.Thread(target=open_when_ready,daemon=True).start()
    uvicorn.run('app.discussion_app:app',host='127.0.0.1',port=PORT)
