# Server kecil: nyajiin file + nyimpen state draft (tanpa library tambahan).
# Lokal : python server.py  -> http://localhost:8080
# Online: dipakai di Render (port dari env PORT, PIN dari env PIN)
import http.server, json, os, re, threading, time
os.chdir(os.path.dirname(os.path.abspath(__file__)))
PORT = int(os.environ.get("PORT", 8080))
PIN = os.environ.get("PIN", "")   # kosong = tanpa PIN (mode lokal)
SAVE = "state.json"               # draft disimpan di sini supaya tidak hilang saat server restart
LOCK = threading.Lock()
# hanya file ini yang boleh dibuka dari luar
PUBLIC = re.compile(r"^/(overlay\.html|control\.html|draft_pick\.png|heroes/[a-z0-9]+\.png)$")

try:
    with open(SAVE, encoding="utf-8") as f: STATE = json.load(f)
except (OSError, ValueError):
    STATE = {}

class H(http.server.SimpleHTTPRequestHandler):
    def do_GET(self):
        if self.path.split('?')[0] == '/state':
            self.send_response(200); self.send_header('Content-Type','application/json')
            self.send_header('Cache-Control','no-store')
            self.send_header('X-Now', str(int(time.time()*1000)))   # jam server, untuk timer
            self.end_headers()
            self.wfile.write(json.dumps(STATE).encode())
        else: super().do_GET()
    def send_head(self):   # dipakai GET dan HEAD
        if not PUBLIC.match(self.path.split('?')[0]):
            self.send_error(404); return None
        return super().send_head()
    def do_POST(self):
        global STATE
        if self.path != '/state': return self.send_error(404)
        if PIN and self.headers.get('X-Pin','') != PIN:
            self.send_response(401); self.end_headers(); self.wfile.write(b'pin salah'); return
        try:
            n = int(self.headers.get('Content-Length',0))
            if not 0 <= n <= 20000: raise ValueError
            data = json.loads(self.rfile.read(n) or b'{}')
            if not isinstance(data, dict): raise ValueError
        except ValueError:
            return self.send_error(400)
        with LOCK:
            STATE = data
            with open(SAVE + ".tmp", "w", encoding="utf-8") as f: json.dump(data, f)
            os.replace(SAVE + ".tmp", SAVE)
        self.send_response(200); self.end_headers(); self.wfile.write(b'ok')
    def log_message(self,*a): pass

print(f"Server jalan di port {PORT}" + (" (PIN aktif)" if PIN else " (tanpa PIN)"))
print(f"Lokal: http://localhost:{PORT}/overlay.html  dan  /control.html")
http.server.ThreadingHTTPServer(('0.0.0.0',PORT),H).serve_forever()
