# SPDX-License-Identifier: GPL-3.0-or-later
"""Lokaler Server fuer auswahl.html: Vorschau mit derselben Bildverarbeitung wie build_fan.py.
Start: python3 tool.py  ->  http://127.0.0.1:8765/auswahl.html"""
import json, subprocess, sys, threading, cv2
from http.server import ThreadingHTTPServer, SimpleHTTPRequestHandler
import build_fan as bf
LOCK = threading.Lock()
import glob, os
EXT = ('.png', '.jpg', '.jpeg')
def images():  # eigene Bilder in bilder/ (nicht im Repo), Beispiele in beispiele/
    return sorted(f for d in ('bilder', 'beispiele') for f in glob.glob(d + '/*') if f.lower().endswith(EXT))

class H(SimpleHTTPRequestHandler):
    def log_message(self, *a): pass
    def end_headers(self): self.send_header('Cache-Control', 'no-store'); super().end_headers()
    def send(self, body, ctype, code=200):
        self.send_response(code); self.send_header('Content-Type', ctype); self.send_header('Content-Length', str(len(body))); self.end_headers(); self.wfile.write(body)
    def do_GET(self):
        if self.path == '/api/bilder': return self.send(json.dumps(images()).encode(), 'application/json')
        super().do_GET()
    def do_POST(self):
        try:
            d = json.loads(self.rfile.read(int(self.headers['Content-Length'])))
            S = d['settings']
            if S['bild'] not in images(): return self.send(b'bild', 'text/plain', 400)
            if self.path == '/api/bild':
                with LOCK:
                    bf.configure(S); g = bf.tone()
                ok, b = cv2.imencode('.jpg', (cv2.resize(g, None, fx=.5, fy=.5, interpolation=cv2.INTER_AREA) * 255).astype('uint8'), [cv2.IMWRITE_JPEG_QUALITY, 90])
                return self.send(b.tobytes(), 'image/jpeg')
            if self.path == '/api/faecher':
                with LOCK:
                    bf.configure(S); img = bf.fan_preview(bf.prep(), d['mode'])
                return self.send(cv2.imencode('.png', img)[1].tobytes(), 'image/png')
            if self.path == '/api/auto':  # Hautton-Erkennung -> Tonwerte-Vorschlag
                with LOCK:
                    bf.configure(S); r, n = bf.auto_tone()
                return self.send(json.dumps({'bearbeitung': r, 'gesichter': n}).encode(), 'application/json')
            if self.path in ('/api/speichern', '/api/bauen'):
                json.dump(S, open('settings.json', 'w'), indent=1, ensure_ascii=False)
                if self.path == '/api/speichern': return self.send(b'gespeichert', 'text/plain')
                r = subprocess.run([sys.executable, 'build_fan.py', '3mf'], capture_output=True, text=True, timeout=600)
                subprocess.run([sys.executable, 'build_fan.py', 'vorschau'])
                return self.send(((r.stdout[-400:] + r.stderr[-600:]) or 'fertig: fan-eigen.3mf').encode(), 'text/plain')
            self.send(b'?', 'text/plain', 404)
        except Exception as e:
            self.send(repr(e).encode(), 'text/plain', 500)

ThreadingHTTPServer(('127.0.0.1', 8765), H).serve_forever()
