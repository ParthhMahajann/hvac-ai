import argparse, socket, threading, http.client, time
from werkzeug.serving import ThreadedWSGIServer


class DemoServer(ThreadedWSGIServer):
    allow_reuse_address = False

    def server_bind(self):
        if hasattr(socket, 'SO_EXCLUSIVEADDRUSE'):
            self.socket.setsockopt(socket.SOL_SOCKET, socket.SO_EXCLUSIVEADDRUSE, 1)
        super().server_bind()


if __name__=='__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--port', type=int, default=8090)
    args = parser.parse_args()
    if not 1 <= args.port <= 65535:
        parser.error('port must be between 1 and 65535')
    began=time.perf_counter()
    from .main import app
    for candidate in (args.port, 0):
        try:
            server = DemoServer('127.0.0.1', candidate, app)
        except SystemExit as exc:
            if candidate and exc.code == 1:
                print(f'Port {candidate} unavailable. Trying an automatic port.', flush=True)
                continue
            raise
        p = server.server_port
        worker=threading.Thread(target=server.serve_forever,daemon=True);worker.start()
        print(f"HVAC Revenue Operations: http://127.0.0.1:{p}",flush=True)
        conn=http.client.HTTPConnection('127.0.0.1',p,timeout=5)
        try:
            conn.request('GET','/api/health');r=conn.getresponse()
            print(f"Health HTTP {r.status}: {r.read().decode().strip()} | startup {time.perf_counter()-began:.2f}s",flush=True)
        finally:conn.close()
        schedule = None
        if app.config.get('OFFICE'):
            from .reviews import start
            schedule = start()
        try:worker.join()
        except KeyboardInterrupt:server.shutdown()
        finally:
            if schedule:
                schedule.set()
        break
    else:raise SystemExit('No free demo ports')
