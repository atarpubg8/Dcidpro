#!/usr/bin/env python3
import json
from http.server import HTTPServer, BaseHTTPRequestHandler
from urllib.parse import urlparse, parse_qs
import os

# Ayarlar
PORT = 10000
DATA_FILE = 'dcid.txt'

def veriyi_oku():
    veri_sozlugu = {}
    try:
        if not os.path.exists(DATA_FILE):
            return {}

        with open(DATA_FILE, 'r', encoding='utf-8', errors='ignore') as f:
            satirlar = f.readlines()
        
        mevcut = {}
        for satir in satirlar:
            satir = satir.strip()
            if satir.startswith("DİSCORD ID:"):
                mevcut['discord_id'] = satir.replace("DİSCORD ID:", "").strip()
            elif satir.startswith("EPOSTA:"):
                mevcut['email'] = satir.replace("EPOSTA:", "").strip()
            elif satir.startswith("TARİH:"):
                mevcut['tarih'] = satir.replace("TARİH:", "").strip()
            elif satir.startswith("------------------------------"):
                if mevcut.get('discord_id') and mevcut.get('email'):
                    veri_sozlugu[mevcut['discord_id']] = mevcut.copy()
                    veri_sozlugu[mevcut['email']] = mevcut.copy()
                mevcut = {}
    except Exception as e:
        print(f"Veri okuma hatası: {e}")
        
    return veri_sozlugu

class SimpleAPIHandler(BaseHTTPRequestHandler):
    def do_GET(self):
        parsed_url = urlparse(self.path)
        
        # Ana sayfa
        if parsed_url.path == '/':
            self.send_response(200)
            self.send_header('Content-type', 'text/html; charset=utf-8')
            self.end_headers()
            html = """
            <html><body>
            <h1>Discord Lookup API Çalışıyor</h1>
            <p>Kullanım:<br>
            <b>Discord ID ile:</b> <code>/ara?q=945985471727</code><br>
            <b>E-posta ile:</b> <code>/ara?q=ilgarsdiscord@gmail.com</code>
            </p>
            </body></html>
            """
            self.wfile.write(html.encode('utf-8'))
            return

        # Arama fonksiyonu
        elif parsed_url.path == '/ara':
            query_params = parse_qs(parsed_url.query)
            sorgu = query_params.get('q', [None])[0]

            if not sorgu:
                self.send_json({"hata": "Lütfen bir Discord ID veya E-posta giriniz. Örn: /ara?q=945985471727"}, 400)
                return

            veritabani = veriyi_oku()
            sonuc = veritabani.get(sorgu.strip())

            if sonuc:
                self.send_json(sonuc, 200)
            else:
                self.send_json({"hata": "Veri tabanında böyle bir kayıt bulunamadı"}, 404)
            return
        
        # Bulunamayan sayfa
        else:
            self.send_json({"hata": "Sayfa bulunamadı. Kullanım: /ara?q=ID"}, 404)

    def send_json(self, data, status_code):
        self.send_response(status_code)
        self.send_header('Content-type', 'application/json; charset=utf-8')
        self.end_headers()
        self.wfile.write(json.dumps(data, ensure_ascii=False).encode('utf-8'))

if __name__ == '__main__':
    print(f"🚀 API başlatılıyor... Port: {PORT}")
    server = HTTPServer(('0.0.0.0', PORT), SimpleAPIHandler)
    server.serve_forever()
